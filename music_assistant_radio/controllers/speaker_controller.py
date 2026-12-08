from typing import Annotated

from fastapi import APIRouter, Body, Depends

from music_assistant_radio.models.speaker import Speaker
from music_assistant_radio.services.music_assistant import MusicAssistant
from music_assistant_radio.services.speakers import Speakers

router: APIRouter = APIRouter()


# region Speakers

@router.get("/api/speakers")
async def list_registered_speakers(speakers: Annotated[Speakers, Depends()]) -> list[dict]:
    return await speakers.get_registered_speakers()


@router.get("/api/speakers/all")
async def list_music_assistant_speakers(speakers: Annotated[Speakers, Depends()]) -> list[dict]:
    return await speakers.get_music_assistant_speakers()


@router.post("/api/speakers/{speaker_id}", status_code=201)
async def register_speaker(speakers: Annotated[Speakers, Depends()], speaker_id: str) -> Speaker:
    return await speakers.register_speaker(speaker_id)


@router.delete("/api/speakers/{speaker_id}", status_code=204)
async def unregister_speaker(speakers: Annotated[Speakers, Depends()], speaker_id: str) -> None:
    await speakers.unregister_speaker(speaker_id)

# endregion


# region Radio

@router.put("/api/speakers/{speaker_id}/radio", status_code=204)
async def move_speaker_to_radio(
    speakers: Annotated[Speakers, Depends()],
    speaker_id: str,
    radio_id: Annotated[int, Body(embed=True)],
) -> None:
    await speakers.move_speaker_to_radio(speaker_id, radio_id)


@router.delete("/api/speakers/{speaker_id}/radio", status_code=204)
async def remove_speaker_from_radio(speakers: Annotated[Speakers, Depends()], speaker_id: str) -> None:
    await speakers.remove_speaker_from_radio(speaker_id)

# endregion


# region Power and volume

@router.post("/api/speakers/{speaker_id}/power", status_code=204)
async def set_speaker_power(
    speakers: Annotated[Speakers, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    speaker_id: str,
    powered: Annotated[bool, Body(embed=True)],
) -> None:
    speaker: Speaker = await speakers.get_speaker(speaker_id)
    await music_assistant.set_player_power(speaker.id, powered)


@router.post("/api/speakers/{speaker_id}/volume", status_code=204)
async def set_speaker_volume(
    speakers: Annotated[Speakers, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    speaker_id: str,
    volume_level: Annotated[int, Body(embed=True, ge=0, le=100)],
) -> None:
    speaker: Speaker = await speakers.get_speaker(speaker_id)
    await music_assistant.set_player_volume(speaker.id, volume_level)

# endregion
