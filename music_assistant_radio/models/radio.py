from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from music_assistant_radio.models.speaker import Speaker


class Radio(SQLModel, table=True):
    __tablename__ = "radios"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, unique=True)
    # The sync group of Music Assistant that plays the radio and holds its queue
    player_id: str = Field(max_length=255, unique=True)
    # Set when sync_radio paused the radio because none of its speakers could play; it resumes once one can
    paused_without_speakers: bool = Field(default=False)
    # Read by sync_radio; deleting the radio leaves its speakers in no radio, they are not deleted
    speakers: list["Speaker"] = Relationship(back_populates="radio")
