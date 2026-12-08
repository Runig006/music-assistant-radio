from typing import Annotated

from fastapi import Depends, HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from music_assistant_radio.database import get_session
from music_assistant_radio.models.radio import Radio
from music_assistant_radio.models.speaker import Speaker
from music_assistant_radio.services.music_assistant import MusicAssistant
from music_assistant_radio.services.radios import Radios


class Speakers:
    # Registered speakers and the radio each one plays. Every change is saved first and then the radios it
    # touches are synced, so Music Assistant matches the database
    def __init__(
        self,
        session: Annotated[AsyncSession, Depends(get_session)],
        music_assistant: Annotated[MusicAssistant, Depends()],
        radios: Annotated[Radios, Depends()],
    ) -> None:
        self.session: AsyncSession = session
        self.music_assistant: MusicAssistant = music_assistant
        self.radios: Radios = radios

    # region Speakers

    async def get_speaker(self, speaker_id: str) -> Speaker:
        speaker: Speaker | None = await self.session.get(Speaker, speaker_id)
        if speaker is None:
            raise HTTPException(status_code=404, detail=f"Speaker {speaker_id} is not registered")
        return speaker

    async def get_registered_speakers(self) -> list[dict]:
        # The registered speakers with their state in Music Assistant. One Music Assistant no longer has
        # is still listed, with in_music_assistant false, so it can be unregistered
        speakers: dict[str, Speaker] = {speaker.id: speaker for speaker in (await self.session.exec(select(Speaker))).all()}
        players: list[dict] = await self.music_assistant.get_speaker_players()
        result: list[dict] = []
        for player in players:
            if player["player_id"] in speakers:
                speaker: Speaker = speakers.pop(player["player_id"])
                result.append(self.build_speaker_view(speaker.id, player) | {"radio_id": speaker.radio_id})
        for speaker in speakers.values():
            result.append(self.build_speaker_view(speaker.id, None) | {"radio_id": speaker.radio_id})
        return result

    async def get_music_assistant_speakers(self) -> list[dict]:
        # Every speaker Music Assistant has, registered or not, for the settings window; plus the registered
        # ones it no longer has
        registered_ids: set[str] = set((await self.session.exec(select(Speaker.id))).all())
        players: list[dict] = await self.music_assistant.get_speaker_players()
        result: list[dict] = []
        for player in players:
            result.append(self.build_speaker_view(player["player_id"], player) | {"registered": player["player_id"] in registered_ids})
            registered_ids.discard(player["player_id"])
        for speaker_id in sorted(registered_ids):
            result.append(self.build_speaker_view(speaker_id, None) | {"registered": True})
        return result

    async def register_speaker(self, speaker_id: str) -> Speaker:
        if await self.session.get(Speaker, speaker_id) is not None:
            raise HTTPException(status_code=409, detail=f"Speaker {speaker_id} is already registered")
        players: list[dict] = await self.music_assistant.get_speaker_players()
        if speaker_id not in [player["player_id"] for player in players]:
            raise HTTPException(status_code=404, detail=f"Music Assistant has no speaker {speaker_id}")
        speaker: Speaker = Speaker(id=speaker_id)
        self.session.add(speaker)
        await self.session.commit()
        await self.session.refresh(speaker)
        return speaker

    async def unregister_speaker(self, speaker_id: str) -> None:
        speaker: Speaker = await self.get_speaker(speaker_id)
        radio: Radio | None = None
        if speaker.radio_id is not None:
            radio = await self.radios.get_radio(speaker.radio_id)
        await self.session.delete(speaker)
        await self.session.commit()
        # Out of the group of the radio it was in
        if radio is not None:
            await self.radios.sync_radio(radio)

    def build_speaker_view(self, speaker_id: str, player: dict | None) -> dict:
        # player is None when Music Assistant does not have the speaker
        if player is None:
            return {
                "id": speaker_id,
                "name": None,
                "model": None,
                "manufacturer": None,
                "available": False,
                "powered": None,
                "volume_level": None,
                "in_music_assistant": False,
            }
        return {
            "id": speaker_id,
            "name": player["display_name"],
            "model": player["device_info"]["model"],
            "manufacturer": player["device_info"]["manufacturer"],
            "available": player["available"],
            "powered": player["powered"],
            "volume_level": player["volume_level"],
            "in_music_assistant": True,
        }

    # endregion

    # region Radio

    async def move_speaker_to_radio(self, speaker_id: str, radio_id: int) -> None:
        # Moves the speaker here, out of the radio it was in. It is kept even while it is off:
        # sync_radio puts it in the group once it can play again
        speaker: Speaker = await self.get_speaker(speaker_id)
        radio: Radio = await self.radios.get_radio(radio_id)
        old_radio: Radio | None = None
        if speaker.radio_id is not None:
            old_radio = await self.radios.get_radio(speaker.radio_id)
        if old_radio is not None and old_radio.id == radio.id:
            old_radio = None
        speaker.radio_id = radio.id
        self.session.add(speaker)
        await self.session.commit()
        # The old radio first, so the speaker has left its group before it joins the new one
        if old_radio is not None:
            await self.radios.sync_radio(old_radio)
        await self.radios.sync_radio(radio)

    async def remove_speaker_from_radio(self, speaker_id: str) -> None:
        # Leaves the speaker registered, in no radio; nothing to do when it already is in none
        speaker: Speaker = await self.get_speaker(speaker_id)
        radio: Radio | None = None
        if speaker.radio_id is not None:
            radio = await self.radios.get_radio(speaker.radio_id)
        if radio is None:
            return
        speaker.radio_id = None
        self.session.add(speaker)
        await self.session.commit()
        await self.radios.sync_radio(radio)

    # endregion
