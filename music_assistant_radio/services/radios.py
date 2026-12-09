import asyncio
import random
import time
from typing import Annotated

from fastapi import Depends, HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel.sql.expression import SelectOfScalar

from music_assistant_radio.database import get_session
from music_assistant_radio.models.radio import Radio
from music_assistant_radio.services.music_assistant import MusicAssistant
from music_assistant_radio.services.radio_downloads import RadioDownloads, get_radio_downloads

# Tries to sync a radio before giving up when Music Assistant fails (5xx): a restart or a hiccup passes in seconds
SYNC_ATTEMPTS: int = 3
# Seconds between two tries to sync a radio
SYNC_RETRY_DELAY: int = 2
# A radio created without a name gets a noun and a colour. Only colours that do not change with the
# gender of the noun, so any pair reads right
RANDOM_NAME_NOUNS: tuple[str, ...] = (
    "Nube", "Faro", "Pulpo", "Cometa", "Zorro", "Luna", "Búho", "Volcán", "Isla", "Ballena", "Trueno", "Brújula",
    "Ancla", "Lince", "Tormenta", "Coral", "Bosque", "Medusa", "Satélite", "Gato", "Vela", "Río", "Estrella", "Ola",
)
RANDOM_NAME_COLORS: tuple[str, ...] = (
    "Naranja", "Azul", "Violeta", "Verde", "Turquesa", "Lila", "Rosa", "Añil", "Gris", "Marrón", "Fucsia", "Celeste",
)
# Random names tried before falling back to the first free "Radio 2", "Radio 3"...
RANDOM_NAME_ATTEMPTS: int = 10


class Radios:
    # Every change is saved first and then MusicAssistant.sync_radio makes Music Assistant match it.
    # Which speakers a radio has is managed by Speakers
    def __init__(
        self,
        session: Annotated[AsyncSession, Depends(get_session)],
        music_assistant: Annotated[MusicAssistant, Depends()],
        radio_downloads: Annotated[RadioDownloads, Depends(get_radio_downloads)],
    ) -> None:
        self.session: AsyncSession = session
        self.music_assistant: MusicAssistant = music_assistant
        self.radio_downloads: RadioDownloads = radio_downloads

    # region Radios

    async def get_all_radios(self) -> list[Radio]:
        return list((await self.session.exec(select(Radio).order_by(Radio.name))).all())

    async def get_all_radio_views(self) -> list[dict]:
        # The radios with what each one plays: two calls to Music Assistant, however many radios there are
        radios: list[Radio] = await self.get_all_radios()
        queues: dict[str, dict] = {}
        for queue in await self.music_assistant.get_all_queues():
            queues[queue["queue_id"]] = queue
        groups: dict[str, dict] = {}
        for player in await self.music_assistant.get_all_players():
            groups[player["player_id"]] = player
        result: list[dict] = []
        for radio in radios:
            result.append(self.build_radio_view(radio, queues.get(radio.player_id), groups.get(radio.player_id)))
        return result

    def build_radio_view(self, radio: Radio, queue: dict | None, group: dict | None) -> dict:
        # queue and group are None while Music Assistant has not loaded the group: it is starting or the group is disabled
        view: dict = {
            "id": radio.id,
            "name": radio.name,
            "player_id": radio.player_id,
            "paused_without_speakers": radio.paused_without_speakers,
            "download": self.radio_downloads.get_radio_download_status(radio.id),
        }
        if queue is None or group is None:
            return view | {
                "available": False,
                "state": None,
                "volume_level": None,
                "shuffle_enabled": False,
                "repeat_mode": "off",
                "current_index": None,
                "current_item": None,
                "elapsed_time": None,
                "items": 0,
            }
        else:
            elapsed_time: float = queue["elapsed_time"]
            if queue["state"] == "playing":
                # Music Assistant updates elapsed_time every few seconds: what played since then is added
                elapsed_time += time.time() - queue["elapsed_time_last_updated"]
            return view | {
                "available": group["available"],
                "state": queue["state"],
                "volume_level": group["group_volume"],
                "shuffle_enabled": queue["shuffle_enabled"],
                "repeat_mode": queue["repeat_mode"],
                "current_index": queue["current_index"],
                "current_item": queue["current_item"],
                "elapsed_time": elapsed_time,
                "items": queue["items"],
            }

    async def get_radio(self, radio_id: int) -> Radio:
        radio: Radio | None = await self.session.get(Radio, radio_id)
        if radio is None:
            raise HTTPException(status_code=404, detail=f"Radio {radio_id} does not exist")
        return radio

    async def create_radio(self, name: str | None) -> Radio:
        radio_name: str
        if name is None:
            radio_name = await self.generate_radio_name()
        else:
            if await self.is_radio_name_taken(name, None):
                raise HTTPException(status_code=409, detail=f"There is already a radio named '{name}'")
            radio_name = name
        radio: Radio = Radio(name=radio_name, player_id="")
        await self.music_assistant.ensure_radio_group_player(radio)
        self.session.add(radio)
        try:
            await self.session.commit()
        except Exception:
            # No group in Music Assistant without its radio
            await self.session.rollback()
            await self.music_assistant.remove_group_player(radio.player_id)
            raise
        await self.session.refresh(radio)
        return radio

    async def rename_radio(self, radio_id: int, name: str) -> None:
        radio: Radio = await self.get_radio(radio_id)
        # Its own name is no conflict, also with other capitals or accents
        if await self.is_radio_name_taken(name, radio.id):
            raise HTTPException(status_code=409, detail=f"There is already a radio named '{name}'")
        # Taken now: a rollback expires the radio, and an expired attribute cannot be loaded in async
        player_id: str = radio.player_id
        old_name: str = radio.name
        # The group first: when Music Assistant fails, the database keeps the old name
        await self.music_assistant.rename_group_player(player_id, name)
        radio.name = name
        self.session.add(radio)
        try:
            await self.session.commit()
        except Exception:
            # The group keeps the name of its radio
            await self.session.rollback()
            await self.music_assistant.rename_group_player(player_id, old_name)
            raise

    async def delete_radio(self, radio_id: int) -> None:
        radio: Radio = await self.get_radio(radio_id)
        await self.music_assistant.remove_group_player(radio.player_id)
        # Its speakers stay registered, in no radio: speakers.radio_id is ON DELETE SET NULL
        await self.session.delete(radio)
        await self.session.commit()

    async def is_radio_name_taken(self, name: str, excluded_radio_id: int | None) -> bool:
        # Compared by the database, with the collation of the unique index on radios.name: what it would
        # refuse on commit is refused here first, with a 409
        query: SelectOfScalar[Radio] = select(Radio).where(Radio.name == name)
        if excluded_radio_id is not None:
            query = query.where(Radio.id != excluded_radio_id)
        return (await self.session.exec(query)).first() is not None

    async def generate_radio_name(self) -> str:
        for _attempt in range(RANDOM_NAME_ATTEMPTS):
            name: str = f"{random.choice(RANDOM_NAME_NOUNS)} {random.choice(RANDOM_NAME_COLORS)}"
            if not await self.is_radio_name_taken(name, None):
                return name
        # The random names keep clashing: the first free number, from 2 like a second radio
        number: int = 2
        while await self.is_radio_name_taken(f"Radio {number}", None):
            number += 1
        return f"Radio {number}"

    # endregion

    # region Sync

    async def sync_radio(self, radio: Radio) -> None:
        attempt: int = 1
        while True:
            # Read again on every attempt: a rollback expires the radio and its speakers, and in async
            # an expired attribute cannot be loaded on access
            await self.session.refresh(radio)
            await self.session.refresh(radio, ["speakers"])
            try:
                await self.music_assistant.sync_radio(radio)
                break
            except HTTPException as error:
                # Only Music Assistant failing (5xx) can be temporary: a 4xx is about the request and would fail again
                is_last_attempt: bool = attempt == SYNC_ATTEMPTS
                if error.status_code < 500 or is_last_attempt:
                    raise
                # The failed attempt may have changed the radio in the session: undo that before trying again
                await self.session.rollback()
                attempt += 1
                await asyncio.sleep(SYNC_RETRY_DELAY)
        # sync_radio may have changed the group or the pause flag
        self.session.add(radio)
        await self.session.commit()

    async def sync_all_radios(self) -> list[dict]:
        # One radio that fails must not keep the others from syncing: it is listed and the next one is tried
        failures: list[dict] = []
        radios: list[Radio] = await self.get_all_radios()
        for radio in radios:
            try:
                await self.sync_radio(radio)
            except HTTPException as error:
                # Taken before the rollback: it expires the radio, and an expired attribute cannot be loaded in async
                failure: dict = {"radio_id": radio.id, "name": radio.name, "status_code": error.status_code, "detail": error.detail}
                await self.session.rollback()
                failures.append(failure)
        return failures

    # endregion
