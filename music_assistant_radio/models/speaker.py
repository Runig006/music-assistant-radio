from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from music_assistant_radio.models.radio import Radio


class Speaker(SQLModel, table=True):
    __tablename__ = "speakers"

    # The player id of the speaker in Music Assistant. Only registered speakers exist for the app; their
    # name, power and volume belong to Music Assistant and are read from there, never stored
    id: str = Field(primary_key=True, max_length=255)
    # None while the speaker is in no radio; a speaker belongs to one radio at most
    radio_id: int | None = Field(default=None, foreign_key="radios.id", ondelete="SET NULL")
    # Optional["Radio"], not "Radio | None": SQLModel only unwraps a real Optional to the class name "Radio";
    # a fully quoted annotation reaches SQLAlchemy as the class name "Radio | None" and the mappers fail
    radio: Optional["Radio"] = Relationship(back_populates="speakers")
