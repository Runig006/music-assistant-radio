import asyncio
import time
import unicodedata
import uuid
from typing import Annotated, Literal

import httpx2
from fastapi import Depends, HTTPException

from music_assistant_radio.http_client import get_http_client
from music_assistant_radio.models.radio import Radio
from music_assistant_radio.settings import Settings, get_settings

# The provider of permanent sync groups, built into Music Assistant: every radio is one of its groups
SYNC_GROUP_PROVIDER: str = "sync_group"
# Player types that play audio themselves; groups, protocols, displays and the like are no speakers
SPEAKER_TYPES: set[str] = {"player", "multi_channel", "stereo_pair"}
# Seconds a song found by title may differ from the downloaded one
DURATION_TOLERANCE: int = 2
# Seconds between two searches while waiting for a downloaded song
SONG_WAIT_INTERVAL: int = 3


class MusicAssistant:
    def __init__(
        self,
        settings: Annotated[Settings, Depends(get_settings)],
        http_client: Annotated[httpx2.AsyncClient, Depends(get_http_client)],
    ) -> None:
        self.url: str = settings.ma_url.rstrip("/")
        self.token: str = settings.ma_token_file.read_text().strip()
        self.provider: str = settings.ma_provider
        self.song_wait_timeout: int = settings.song_wait_timeout
        self.http_client: httpx2.AsyncClient = http_client

    # region Players

    async def get_speaker_players(self) -> list[dict]:
        # Every player of Music Assistant that is a speaker, registered in the app or not
        players: list[dict] = await self.send_command("players/all", {})
        speakers: list[dict] = []
        for player in players:
            if player["type"] in SPEAKER_TYPES:
                speakers.append(player)
        return speakers

    async def set_player_power(self, player_id: str, powered: bool) -> None:
        await self.send_command("players/cmd/power", {"player_id": player_id, "powered": powered})

    async def set_player_volume(self, player_id: str, volume_level: int) -> None:
        await self.send_command("players/cmd/volume_set", {"player_id": player_id, "volume_level": volume_level})

    async def set_group_volume(self, player_id: str, volume_level: int) -> None:
        await self.send_command("players/cmd/group_volume", {"player_id": player_id, "volume_level": volume_level})

    # endregion

    # region Radio sync

    async def sync_radio(self, radio: Radio) -> None:
        # Brings Music Assistant in line with the radio, whatever state it is in: one missing speaker or
        # twenty extra ones. Only the speakers of the radio that can play right now are members of its
        # group, anything else is taken out. May change radio.player_id and radio.paused_without_speakers;
        # the caller saves the radio
        await self.ensure_radio_group_player(radio)
        group: dict | None = await self.send_command("players/get", {"player_id": radio.player_id})
        if group is None:
            # Music Assistant keeps its config but has not loaded it: it is starting or the group is disabled
            return
        radio_speaker_ids: set[str] = {speaker.id for speaker in radio.speakers}
        wanted_members: set[str] = set()
        for player in await self.get_speaker_players():
            # powered is None for a speaker without power control, which is always on
            can_play: bool = player["available"] and player["powered"] is not False
            if player["player_id"] in radio_speaker_ids and can_play:
                wanted_members.add(player["player_id"])
        current_members: set[str] = set(group["group_members"])
        members_to_add: list[str] = sorted(wanted_members - current_members)
        members_to_remove: list[str] = sorted(current_members - wanted_members)
        # Paused before the last speaker leaves: an empty group does not play, so it would not be paused
        if len(wanted_members) == 0:
            await self.pause_radio_without_speakers(radio)
        if len(members_to_add) > 0 or len(members_to_remove) > 0:
            args: dict = {
                "target_player": radio.player_id,
                "player_ids_to_add": members_to_add,
                "player_ids_to_remove": members_to_remove,
            }
            await self.send_command("players/cmd/set_members", args)
        if len(wanted_members) > 0 and radio.paused_without_speakers:
            await self.resume_radio_with_speakers(radio)

    async def ensure_radio_group_player(self, radio: Radio) -> None:
        # Creates a group only when Music Assistant has no config at all for the radio's group, so a group
        # that is just not loaded yet is never duplicated. Before creating one it takes over a group named
        # like the radio, the one a failed attempt may have left behind
        configs: list[dict] = await self.send_command("config/players", {})
        groups: list[dict] = [config for config in configs if config["player_type"] == "group"]
        for group in groups:
            if group["player_id"] == radio.player_id:
                return
        for group in groups:
            if radio.name in (group["name"], group["default_name"]):
                radio.player_id = group["player_id"]
                return
        created_group: dict = await self.create_group_player(radio.name)
        radio.player_id = created_group["player_id"]

    async def create_group_player(self, name: str) -> dict:
        # Dynamic, so speakers can join and leave while it plays; it starts with none, sync_radio fills it
        args: dict = {"provider": SYNC_GROUP_PROVIDER, "name": name, "members": [], "dynamic": True}
        return await self.send_command("players/create_group_player", args)

    async def remove_group_player(self, player_id: str) -> None:
        await self.send_command("players/remove_group_player", {"player_id": player_id})

    async def pause_radio_without_speakers(self, radio: Radio) -> None:
        queue: dict = await self.get_queue(radio.player_id)
        if queue["state"] == "playing":
            await self.send_command("player_queues/pause", {"queue_id": radio.player_id})
            radio.paused_without_speakers = True

    async def resume_radio_with_speakers(self, radio: Radio) -> None:
        # Only what sync_radio paused itself: a radio paused by hand stays paused
        radio.paused_without_speakers = False
        queue: dict = await self.get_queue(radio.player_id)
        if queue["state"] == "paused":
            await self.send_command("player_queues/resume", {"queue_id": radio.player_id})

    # endregion

    # region Queue

    async def get_queue(self, queue_id: str) -> dict:
        queue: dict | None = await self.send_command("player_queues/get", {"queue_id": queue_id})
        if queue is None:
            raise HTTPException(status_code=502, detail=f"Music Assistant has no queue {queue_id}")
        return queue

    async def get_queue_items(self, queue_id: str, limit: int, offset: int) -> list[dict]:
        return await self.send_command("player_queues/items", {"queue_id": queue_id, "limit": limit, "offset": offset})

    async def play_pause(self, queue_id: str) -> None:
        await self.send_command("player_queues/play_pause", {"queue_id": queue_id})

    async def play_next(self, queue_id: str) -> None:
        await self.send_command("player_queues/next", {"queue_id": queue_id})

    async def play_previous(self, queue_id: str) -> None:
        await self.send_command("player_queues/previous", {"queue_id": queue_id})

    async def play_queue_index(self, queue_id: str, index: int) -> None:
        await self.send_command("player_queues/play_index", {"queue_id": queue_id, "index": index})

    async def delete_queue_item(self, queue_id: str, item_id: str) -> None:
        await self.send_command("player_queues/delete_item", {"queue_id": queue_id, "item_id_or_index": item_id})

    async def clear_queue(self, queue_id: str) -> None:
        await self.send_command("player_queues/clear", {"queue_id": queue_id})

    async def play_media(self, queue_id: str, uri: str, option: Literal["replace", "add"]) -> None:
        await self.send_command("player_queues/play_media", {"queue_id": queue_id, "media": [uri], "option": option})

    # endregion

    # region Songs

    async def wait_for_song(self, mbid: str, title: str, duration: float) -> str:
        # Waits for a song just downloaded from YouTube to show up in Navidrome and returns its uri in
        # Music Assistant, ready for play_media
        deadline: float = time.monotonic() + self.song_wait_timeout
        while True:
            uri: str = await self.find_song(mbid, title, duration)
            if uri != "":
                return uri
            if time.monotonic() > deadline:
                raise HTTPException(status_code=504, detail=f"Music Assistant does not have '{title}' yet")
            await asyncio.sleep(SONG_WAIT_INTERVAL)

    async def find_song(self, mbid: str, title: str, duration: float) -> str:
        # By MusicBrainz recording when the librarian identified the song, else by title and duration
        if mbid != "":
            return await self.find_song_by_recording(mbid)
        else:
            return await self.find_song_by_title(title, duration)

    async def find_song_by_recording(self, mbid: str) -> str:
        tracks: list[dict] = await self.search_tracks(mbid, 5)
        if len(tracks) == 0:
            return ""
        return tracks[0]["uri"]

    async def find_song_by_title(self, title: str, duration: float) -> str:
        wanted_title: str = self.normalize_title(title)
        tracks: list[dict] = await self.search_tracks(title, 20)
        for track in tracks:
            # Music Assistant splits "Song (Remix)" into name and version, the downloaded title has both
            track_title: str = self.normalize_title(f"{track['name']} {track['version']}")
            same_duration: bool = track["duration"] is not None and abs(track["duration"] - duration) <= DURATION_TOLERANCE
            if track_title == wanted_title and same_duration:
                return track["uri"]
        return ""

    async def search_tracks(self, query: str, limit: int) -> list[dict]:
        # force_refresh comes from our patch of Music Assistant (patches/music_assistant): without it the
        # first "not found" stays cached for hours. The library is searched too, because Music Assistant
        # leaves out of the provider results the tracks its library already has
        args: dict = {
            "search_query": query,
            "media_types": ["track"],
            "limit": limit,
            "providers": ["library", self.provider],
            "force_refresh": True,
        }
        results: dict = await self.send_command("music/search", args)
        return results["tracks"]

    def normalize_title(self, title: str) -> str:
        decomposed: str = unicodedata.normalize("NFKD", title).casefold()
        characters: list[str] = []
        for character in decomposed:
            if character.isalnum():
                characters.append(character)
        return "".join(characters)

    # endregion

    # region API

    async def send_command(self, command: str, args: dict) -> object:
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}
        payload: dict = {"command": command, "args": args, "message_id": uuid.uuid4().hex}
        try:
            response: httpx2.Response = await self.http_client.post(f"{self.url}/api", headers=headers, json=payload)
        except httpx2.HTTPError as error:
            raise HTTPException(status_code=502, detail=f"Music Assistant, {command}: {error}")
        if response.status_code != 200:
            raise HTTPException(status_code=502, detail=f"Music Assistant, {command}: HTTP {response.status_code} {response.text[:300]}")
        if response.content == b"":
            return None
        else:
            return response.json()

    # endregion
