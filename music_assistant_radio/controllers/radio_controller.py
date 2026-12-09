from typing import Annotated, Literal

from fastapi import APIRouter, Body, Depends, Query
from pydantic import StringConstraints

from music_assistant_radio.models.radio import Radio
from music_assistant_radio.services.music_assistant import MusicAssistant
from music_assistant_radio.services.radio_downloads import RadioDownloads, get_radio_downloads
from music_assistant_radio.services.radios import Radios

router: APIRouter = APIRouter()

# A radio name as the client sends it: the spaces around it do not count, and it has to fit radios.name
RadioName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


# region Radios

@router.get("/api/radios")
async def list_radios(radios: Annotated[Radios, Depends()]) -> list[dict]:
    # With what each radio plays, its volume and its queue settings: the home page draws them all at once
    return await radios.get_all_radio_views()


@router.post("/api/radios", status_code=201)
async def create_radio(
    radios: Annotated[Radios, Depends()],
    name: Annotated[RadioName | None, Body(embed=True)] = None,
) -> Radio:
    # Without a name the server makes one up: the client reads it from the radio it gets back
    return await radios.create_radio(name)


@router.patch("/api/radios/{radio_id}", status_code=204)
async def rename_radio(
    radios: Annotated[Radios, Depends()],
    radio_id: int,
    name: Annotated[RadioName, Body(embed=True)],
) -> None:
    await radios.rename_radio(radio_id, name)


@router.delete("/api/radios/{radio_id}", status_code=204)
async def delete_radio(
    radios: Annotated[Radios, Depends()],
    radio_downloads: Annotated[RadioDownloads, Depends(get_radio_downloads)],
    radio_id: int,
) -> None:
    # A download still running would put its songs into a radio that is gone
    radio_downloads.stop_radio_download(radio_id)
    await radios.delete_radio(radio_id)

# endregion


# region Sync

@router.post("/api/radios/{radio_id}/sync", status_code=204)
async def sync_radio(radios: Annotated[Radios, Depends()], radio_id: int) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await radios.sync_radio(radio)


@router.post("/api/radios/sync", status_code=200)
async def sync_all_radios(radios: Annotated[Radios, Depends()]) -> dict:
    # Every radio is tried, one that fails does not stop the others: the answer lists the ones that failed
    return {"failed": await radios.sync_all_radios()}

# endregion


# region Power and volume

@router.post("/api/radios/{radio_id}/power", status_code=204)
async def set_radio_power(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    powered: Annotated[bool, Body(embed=True)],
) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.set_player_power(radio.player_id, powered)


@router.post("/api/radios/{radio_id}/volume", status_code=204)
async def set_radio_volume(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    volume_level: Annotated[int, Body(embed=True, ge=0, le=100)],
) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.set_group_volume(radio.player_id, volume_level)

# endregion


# region Playback

@router.post("/api/radios/{radio_id}/play", status_code=204)
async def play_media_on_radio(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    uri: Annotated[str, Body(embed=True, min_length=1)],
) -> None:
    # What an NFC tag or a QR code asks for: replace the queue with something Music Assistant already has,
    # such as a playlist
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.play_media(radio.player_id, uri, "replace")


@router.post("/api/radios/{radio_id}/play-pause", status_code=204)
async def play_pause_radio(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.ensure_group_has_members(radio)
    await music_assistant.play_pause(radio.player_id)


@router.post("/api/radios/{radio_id}/next", status_code=204)
async def play_next_on_radio(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.play_next(radio.player_id)


@router.post("/api/radios/{radio_id}/previous", status_code=204)
async def play_previous_on_radio(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.play_previous(radio.player_id)


@router.post("/api/radios/{radio_id}/seek", status_code=204)
async def seek_radio(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    position: Annotated[int, Body(embed=True, ge=0)],
) -> None:
    # Seconds from the start of the song that is playing
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.seek_queue(radio.player_id, position)


@router.post("/api/radios/{radio_id}/shuffle", status_code=204)
async def set_radio_shuffle(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    shuffle_enabled: Annotated[bool, Body(embed=True)],
) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.set_queue_shuffle(radio.player_id, shuffle_enabled)


@router.post("/api/radios/{radio_id}/repeat", status_code=204)
async def set_radio_repeat(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    repeat_mode: Annotated[Literal["off", "one", "all"], Body(embed=True)],
) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.set_queue_repeat(radio.player_id, repeat_mode)

# endregion


# region Queue

@router.get("/api/radios/{radio_id}/queue")
async def get_radio_queue(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> dict:
    radio: Radio = await radios.get_radio(radio_id)
    queue: dict = await music_assistant.get_queue(radio.player_id)
    items: list[dict] = await music_assistant.get_queue_items(radio.player_id, limit, offset)
    return {"queue": queue, "items": items}


@router.post("/api/radios/{radio_id}/queue/{index}/play", status_code=204)
async def play_radio_queue_index(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    index: int,
) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.play_queue_index(radio.player_id, index)


@router.delete("/api/radios/{radio_id}/queue/{item_id}", status_code=204)
async def delete_radio_queue_item(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    item_id: str,
) -> None:
    radio: Radio = await radios.get_radio(radio_id)
    await music_assistant.delete_queue_item(radio.player_id, item_id)

# endregion
