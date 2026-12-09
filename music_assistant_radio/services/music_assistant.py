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
# Songs a search from the app lists
SONG_SEARCH_LIMIT: int = 20
# Music Assistant answers these about the request itself, so our client gets the same status. Any other
# error is a bad gateway for it: 401 and 403 mean our token is wrong, 5xx that Music Assistant failed
PASSED_THROUGH_STATUSES: set[int] = {400, 404, 409, 429}


class MusicAssistant:
    def __init__(
        self,
        settings: Annotated[Settings, Depends(get_settings)],
        http_client: Annotated[httpx2.AsyncClient, Depends(get_http_client)],
    ) -> None:
        self.url: str = settings.ma_url.rstrip("/")
        self.token: str = settings.ma_token
        self.provider: str = settings.ma_provider
        self.song_wait_timeout: int = settings.song_wait_timeout
        self.http_client: httpx2.AsyncClient = http_client

    # region Players

    async def get_all_players(self) -> list[dict]:
        # Speakers, groups and every other kind of player Music Assistant has
        return await self.send_command("players/all", {})

    async def get_speaker_players(self) -> list[dict]:
        # Every player of Music Assistant that is a speaker, registered in the app or not
        players: list[dict] = await self.get_all_players()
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
        # the caller saves the radio and has loaded radio.speakers: an async session cannot load them on access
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
        # like the radio, the one a failed attempt may have left behind. By the name it shows: a renamed
        # group keeps the one it was created with as default_name, and it belongs to another radio now
        configs: list[dict] = await self.send_command("config/players", {})
        groups: list[dict] = [config for config in configs if config["player_type"] == "group"]
        for group in groups:
            if group["player_id"] == radio.player_id:
                return
        for group in groups:
            shown_name: str
            if group["name"] is not None:
                shown_name = group["name"]
            else:
                shown_name = group["default_name"]
            if shown_name == radio.name:
                radio.player_id = group["player_id"]
                return
        created_group: dict = await self.create_group_player(radio.name)
        radio.player_id = created_group["player_id"]

    async def create_group_player(self, name: str) -> dict:
        # Dynamic, so speakers can join and leave while it plays; it starts with none, sync_radio fills it
        args: dict = {"provider": SYNC_GROUP_PROVIDER, "name": name, "members": [], "dynamic": True}
        return await self.send_command("players/create_group_player", args)

    async def rename_group_player(self, player_id: str, name: str) -> None:
        # Saved as the custom name of the group; Music Assistant keeps the one it was created with as default_name
        await self.send_command("config/players/save", {"player_id": player_id, "values": {"name": name}})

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

    async def get_all_queues(self) -> list[dict]:
        return await self.send_command("player_queues/all", {})

    async def get_queue_items(self, queue_id: str, limit: int, offset: int) -> list[dict]:
        return await self.send_command("player_queues/items", {"queue_id": queue_id, "limit": limit, "offset": offset})

    async def ensure_group_has_members(self, radio: Radio) -> None:
        # A group without speakers does not play: refuse before Music Assistant is asked to play or pause it
        group: dict | None = await self.send_command("players/get", {"player_id": radio.player_id})
        if group is None or len(group["group_members"]) == 0:
            raise HTTPException(status_code=409, detail=f"Radio {radio.name} has no speaker that can play")

    async def play_pause(self, queue_id: str) -> None:
        await self.send_command("player_queues/play_pause", {"queue_id": queue_id})

    async def play_next(self, queue_id: str) -> None:
        await self.send_command("player_queues/next", {"queue_id": queue_id})

    async def play_previous(self, queue_id: str) -> None:
        await self.send_command("player_queues/previous", {"queue_id": queue_id})

    async def play_queue_index(self, queue_id: str, index: int) -> None:
        await self.send_command("player_queues/play_index", {"queue_id": queue_id, "index": index})

    async def seek_queue(self, queue_id: str, position: int) -> None:
        await self.send_command("player_queues/seek", {"queue_id": queue_id, "position": position})

    async def set_queue_shuffle(self, queue_id: str, shuffle_enabled: bool) -> None:
        await self.send_command("player_queues/shuffle", {"queue_id": queue_id, "shuffle_enabled": shuffle_enabled})

    async def set_queue_repeat(self, queue_id: str, repeat_mode: Literal["off", "one", "all"]) -> None:
        await self.send_command("player_queues/repeat", {"queue_id": queue_id, "repeat_mode": repeat_mode})

    async def delete_queue_item(self, queue_id: str, item_id: str) -> None:
        await self.send_command("player_queues/delete_item", {"queue_id": queue_id, "item_id_or_index": item_id})

    async def clear_queue(self, queue_id: str) -> None:
        await self.send_command("player_queues/clear", {"queue_id": queue_id})

    async def play_media(self, queue_id: str, uri: str, option: Literal["play", "replace", "add"]) -> None:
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
        tracks: list[dict] = await self.search_tracks(mbid, 5, True)
        if len(tracks) == 0:
            return ""
        return tracks[0]["uri"]

    async def find_song_by_title(self, title: str, duration: float) -> str:
        wanted_title: str = self.normalize_title(title)
        tracks: list[dict] = await self.search_tracks(title, 20, True)
        for track in tracks:
            # Music Assistant splits "Song (Remix)" into name and version, the downloaded title has both
            track_title: str = self.normalize_title(f"{track['name']} {track['version']}")
            same_duration: bool = track["duration"] is not None and abs(track["duration"] - duration) <= DURATION_TOLERANCE
            if track_title == wanted_title and same_duration:
                return track["uri"]
        return ""

    async def search_songs(self, query: str) -> list[dict]:
        # What someone types in the app: the cache is fine, nothing has just been downloaded
        return await self.search_tracks(query, SONG_SEARCH_LIMIT, False)

    async def search_tracks(self, query: str, limit: int, force_refresh: bool) -> list[dict]:
        # force_refresh comes from our patch of Music Assistant (patches/music_assistant): without it the
        # first "not found" stays cached for hours. The library is searched too, because Music Assistant
        # leaves out of the provider results the tracks its library already has
        args: dict = {
            "search_query": query,
            "media_types": ["track"],
            "limit": limit,
            "providers": ["library", self.provider],
            "force_refresh": force_refresh,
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
            detail: str = f"Music Assistant, {command}: HTTP {response.status_code} {response.text[:300]}"
            if response.status_code in PASSED_THROUGH_STATUSES:
                raise HTTPException(status_code=response.status_code, detail=detail)
            else:
                raise HTTPException(status_code=502, detail=detail)
        if response.content == b"":
            return None
        else:
            return response.json()

    # endregion
