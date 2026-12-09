import logging
import os
import re
from pathlib import Path
from typing import Annotated

import yt_dlp
from fastapi import Depends, HTTPException
from mutagen.easyid3 import EasyID3
from mutagen.mp3 import MP3
from ytmusicapi import YTMusic

from music_assistant_radio.settings import Settings, get_settings

log: logging.Logger = logging.getLogger(__name__)
# Songs taken from one link: a Mix or a playlist longer than this is cut
TRACK_LIMIT: int = 100
# Playlist entries read before duplicates are dropped: more than TRACK_LIMIT, since some are duplicates
PLAYLIST_READ_LIMIT: int = TRACK_LIMIT * 2
VIDEO_RE: re.Pattern[str] = re.compile(r"(?:[?&]v=|youtu\.be/|/shorts/|/live/)([A-Za-z0-9_-]{11})")
LIST_RE: re.Pattern[str] = re.compile(r"[?&]list=([A-Za-z0-9_-]+)")
# Characters a file name cannot have
BAD_NAME_RE: re.Pattern[str] = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


def glob_escape(text: str) -> str:
    return re.sub(r"([*?\[])", r"[\1]", text)


class YouTube:
    # Reads a YouTube link into tracks and downloads them into the inbox of the librarian. Blocking
    # calls: the caller runs them in a thread
    def __init__(self, settings: Annotated[Settings, Depends(get_settings)]) -> None:
        self.settings: Settings = settings
        self.inbox_dir: Path = Path(settings.inbox_dir)
        # Downloads are built in .partial and renamed into the inbox when finished
        self.partial_dir: Path = self.inbox_dir / ".partial"
        # The librarian answers every download with a receipt here
        self.receipts_dir: Path = self.inbox_dir / ".receipts"
        # Requests for the librarian to trash the radio songs, answered with a .done file
        self.requests_dir: Path = self.inbox_dir / ".requests"

    # region Links

    def resolve_link(self, url: str) -> dict:
        # A Mix, a playlist or one video. Only a playlist has a title
        clean_url: str = url.strip()
        list_match: re.Match[str] | None = LIST_RE.search(clean_url)
        video_match: re.Match[str] | None = VIDEO_RE.search(clean_url)
        title: str = ""
        raw_tracks: list[dict] = []
        if list_match is not None and list_match.group(1).startswith("RD"):
            raw_tracks = self.read_mix(list_match.group(1), video_match)
        elif list_match is not None:
            info: dict = self.extract_playlist(list_match.group(1))
            title = info["title"]
            for entry in info.get("entries") or []:
                if entry and entry.get("id"):
                    raw_tracks.append({"id": entry["id"], "title": entry.get("title"), "artist": None})
        elif video_match is not None:
            raw_tracks = [{"id": video_match.group(1), "title": None, "artist": None}]
        else:
            raise HTTPException(status_code=400, detail="Not a YouTube video, playlist or Mix link")
        unique_tracks: list[dict] = []
        seen_ids: set[str] = set()
        for track in raw_tracks:
            if track["id"] not in seen_ids:
                seen_ids.add(track["id"])
                unique_tracks.append(track)
        if len(unique_tracks) == 0:
            raise HTTPException(status_code=404, detail="The link has no songs")
        return {"title": title, "tracks": unique_tracks[:TRACK_LIMIT]}

    def read_mix(self, list_id: str, video_match: re.Match[str] | None) -> list[dict]:
        # yt-dlp gives the video Mix of www.youtube, so the YouTube Music one is asked from ytmusicapi
        seed_id: str
        if video_match is not None:
            seed_id = video_match.group(1)
        elif list_id.startswith("RDAMVM"):
            seed_id = list_id[6:17]
        else:
            seed_id = list_id[2:13]
        watch: dict = YTMusic(language="es", location="ES").get_watch_playlist(
            videoId=seed_id, playlistId=list_id, limit=TRACK_LIMIT)
        tracks: list[dict] = []
        for track in watch.get("tracks", []):
            if track.get("videoId"):
                artists: str = ", ".join(artist["name"] for artist in track.get("artists") or [])
                tracks.append({"id": track["videoId"], "title": track.get("title"), "artist": artists})
        return tracks

    def extract_playlist(self, list_id: str) -> dict:
        options: dict = {"quiet": True, "no_warnings": True, "extract_flat": True, "playlistend": PLAYLIST_READ_LIMIT}
        with yt_dlp.YoutubeDL(options) as ydl:
            return ydl.extract_info(f"https://www.youtube.com/playlist?list={list_id}", download=False)

    # endregion

    # region Download

    def ydl_options(self) -> dict:
        options: dict = {
            "format": "bestaudio/best",
            "outtmpl": str(self.partial_dir / "%(id)s.%(ext)s"),
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "writethumbnail": True,
            "postprocessors": [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3"},
                {"key": "FFmpegMetadata", "add_metadata": True},
                {"key": "EmbedThumbnail"},
            ],
        }
        if self.settings.pot_provider_url != "":
            options["extractor_args"] = {"youtubepot-bgutilhttp": {"base_url": [self.settings.pot_provider_url]}}
        return options

    def download_track(self, track: dict) -> dict:
        # Downloads into .partial, writes the tags and renames the mp3 into the inbox, where the librarian takes it
        self.partial_dir.mkdir(parents=True, exist_ok=True)
        self.receipts_dir.mkdir(parents=True, exist_ok=True)
        partial: Path = self.partial_dir / f"{track['id']}.mp3"
        try:
            with yt_dlp.YoutubeDL(self.ydl_options()) as ydl:
                ydl.download([f"https://www.youtube.com/watch?v={track['id']}"])
            if not partial.exists():
                raise RuntimeError(f"yt-dlp did not leave {partial.name}")
            tags: EasyID3 = EasyID3(partial)
            if track.get("title") and track.get("artist"):
                # YouTube Music names are cleaner than the video title
                tags["title"] = track["title"]
                tags["artist"] = track["artist"]
                tags.save()
            title: str = (tags.get("title") or [track["id"]])[0]
            artist: str = (tags.get("artist") or [""])[0]
            duration: float = MP3(partial).info.length
            # A receipt left by an earlier download of this video must not answer for this one
            (self.receipts_dir / f"{track['id']}.json").unlink(missing_ok=True)
            raw_name: str = f"{artist} - {title}" if artist != "" else title
            clean_name: str = BAD_NAME_RE.sub("_", raw_name).strip(" .")[:120]
            name: str = clean_name if clean_name != "" else track["id"]
            target: Path = self.inbox_dir / f"{name}.mp3"
            number: int = 2
            while target.exists():
                target = self.inbox_dir / f"{name} ({number}).mp3"
                number += 1
            os.replace(partial, target)
        finally:
            self.remove_partials(track["id"])
        log.info("Handed to the librarian: %s", target.name)
        return {"title": title, "artist": artist, "duration": duration}

    def remove_partials(self, video_id: str) -> None:
        for path in self.partial_dir.glob(glob_escape(video_id) + ".*"):
            path.unlink(missing_ok=True)

    def remove_leftovers(self) -> None:
        # Half downloads and receipts nobody waited for, left by a run that stopped
        self.partial_dir.mkdir(parents=True, exist_ok=True)
        self.receipts_dir.mkdir(parents=True, exist_ok=True)
        for path in self.partial_dir.iterdir():
            path.unlink(missing_ok=True)
        for path in self.receipts_dir.glob("*.json"):
            path.unlink(missing_ok=True)

    # endregion
