from typing import Annotated

from fastapi import Body, Depends, Query

from music_assistant_radio.app import app
from music_assistant_radio.models.radio import Radio
from music_assistant_radio.services.music_assistant import MusicAssistant
from music_assistant_radio.services.radios import Radios


# region Radios

@app.get("/api/radios")
async def list_radios(radios: Annotated[Radios, Depends()]) -> list[Radio]:
    return radios.get_all_radios()


@app.post("/api/radios", status_code=201)
async def create_radio(
    radios: Annotated[Radios, Depends()],
    name: Annotated[str, Body(embed=True, min_length=1, max_length=100)],
) -> Radio:
    return await radios.create_radio(name)


@app.delete("/api/radios/{radio_id}", status_code=204)
async def delete_radio(radios: Annotated[Radios, Depends()], radio_id: int) -> None:
    await radios.delete_radio(radio_id)

# endregion


# region Power and volume

@app.post("/api/radios/{radio_id}/power", status_code=204)
async def set_radio_power(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    powered: Annotated[bool, Body(embed=True)],
) -> None:
    radio: Radio = radios.get_radio(radio_id)
    await music_assistant.set_player_power(radio.player_id, powered)


@app.post("/api/radios/{radio_id}/volume", status_code=204)
async def set_radio_volume(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    volume_level: Annotated[int, Body(embed=True, ge=0, le=100)],
) -> None:
    radio: Radio = radios.get_radio(radio_id)
    await music_assistant.set_group_volume(radio.player_id, volume_level)

# endregion


# region Playback

@app.post("/api/radios/{radio_id}/play", status_code=204)
async def play_media_on_radio(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    uri: Annotated[str, Body(embed=True, min_length=1)],
) -> None:
    # What an NFC tag or a QR code asks for: replace the queue with something Music Assistant already has,
    # such as a playlist
    radio: Radio = radios.get_radio(radio_id)
    await music_assistant.play_media(radio.player_id, uri, "replace")


@app.post("/api/radios/{radio_id}/play-pause", status_code=204)
async def play_pause_radio(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
) -> None:
    radio: Radio = radios.get_radio(radio_id)
    await music_assistant.play_pause(radio.player_id)


@app.post("/api/radios/{radio_id}/next", status_code=204)
async def play_next_on_radio(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
) -> None:
    radio: Radio = radios.get_radio(radio_id)
    await music_assistant.play_next(radio.player_id)


@app.post("/api/radios/{radio_id}/previous", status_code=204)
async def play_previous_on_radio(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
) -> None:
    radio: Radio = radios.get_radio(radio_id)
    await music_assistant.play_previous(radio.player_id)

# endregion


# region Queue

@app.get("/api/radios/{radio_id}/queue")
async def get_radio_queue(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> dict:
    radio: Radio = radios.get_radio(radio_id)
    queue: dict = await music_assistant.get_queue(radio.player_id)
    items: list[dict] = await music_assistant.get_queue_items(radio.player_id, limit, offset)
    return {"queue": queue, "items": items}


@app.post("/api/radios/{radio_id}/queue/{index}/play", status_code=204)
async def play_radio_queue_index(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    index: int,
) -> None:
    radio: Radio = radios.get_radio(radio_id)
    await music_assistant.play_queue_index(radio.player_id, index)


@app.delete("/api/radios/{radio_id}/queue/{item_id}", status_code=204)
async def delete_radio_queue_item(
    radios: Annotated[Radios, Depends()],
    music_assistant: Annotated[MusicAssistant, Depends()],
    radio_id: int,
    item_id: str,
) -> None:
    radio: Radio = radios.get_radio(radio_id)
    await music_assistant.delete_queue_item(radio.player_id, item_id)

# endregion
