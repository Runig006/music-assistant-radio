from typing import Annotated

from fastapi import Depends, HTTPException
from sqlmodel import Session, select

from music_assistant_radio.database import get_session
from music_assistant_radio.models.radio import Radio
from music_assistant_radio.services.music_assistant import MusicAssistant


class Radios:
    # Every change is saved first and then MusicAssistant.sync_radio makes Music Assistant match it.
    # Which speakers a radio has is managed by Speakers
    def __init__(
        self,
        session: Annotated[Session, Depends(get_session)],
        music_assistant: Annotated[MusicAssistant, Depends()],
    ) -> None:
        self.session: Session = session
        self.music_assistant: MusicAssistant = music_assistant

    # region Radios

    def get_all_radios(self) -> list[Radio]:
        return list(self.session.exec(select(Radio).order_by(Radio.name)).all())

    def get_radio(self, radio_id: int) -> Radio:
        radio: Radio | None = self.session.get(Radio, radio_id)
        if radio is None:
            raise HTTPException(status_code=404, detail=f"Radio {radio_id} does not exist")
        return radio

    async def create_radio(self, name: str) -> Radio:
        taken: Radio | None = self.session.exec(select(Radio).where(Radio.name == name)).first()
        if taken is not None:
            raise HTTPException(status_code=409, detail=f"There is already a radio named '{name}'")
        radio: Radio = Radio(name=name, player_id="")
        await self.music_assistant.ensure_radio_group_player(radio)
        self.session.add(radio)
        try:
            self.session.commit()
        except Exception:
            # No group in Music Assistant without its radio
            self.session.rollback()
            await self.music_assistant.remove_group_player(radio.player_id)
            raise
        self.session.refresh(radio)
        return radio

    async def delete_radio(self, radio_id: int) -> None:
        radio: Radio = self.get_radio(radio_id)
        await self.music_assistant.remove_group_player(radio.player_id)
        # Its speakers stay registered, in no radio: speakers.radio_id is ON DELETE SET NULL
        self.session.delete(radio)
        self.session.commit()

    # endregion

    # region Sync

    async def sync_radio(self, radio: Radio) -> None:
        await self.music_assistant.sync_radio(radio)
        # sync_radio may have changed the group or the pause flag
        self.session.add(radio)
        self.session.commit()

    # endregion
