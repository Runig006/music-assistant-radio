import asyncio
from typing import Annotated

from fastapi import APIRouter, Body, Depends

from music_assistant_radio.models.radio import Radio
from music_assistant_radio.services.radio_downloads import RadioDownloads, get_radio_downloads
from music_assistant_radio.services.radios import Radios
from music_assistant_radio.services.youtube import YouTube

router: APIRouter = APIRouter()


# region YouTube lists

@router.post("/api/radios/{radio_id}/links", status_code=204)
async def add_link_to_radio(
    radio_id: int,
    radios: Annotated[Radios, Depends()],
    youtube: Annotated[YouTube, Depends()],
    radio_downloads: Annotated[RadioDownloads, Depends(get_radio_downloads)],
    url: Annotated[str, Body(embed=True, min_length=1)],
) -> None:
    # The songs of the link go to the end of the radio and download in the background, a few ahead of the
    # one playing. A bad link adds nothing
    radio: Radio = await radios.get_radio(radio_id)
    resolved: dict = await asyncio.to_thread(youtube.resolve_link, url)
    radio_downloads.add_radio_tracks(radio.id, radio.player_id, resolved["tracks"])

# endregion


# region Radio songs

@router.post("/api/radio-songs/purge")
async def request_radio_songs_purge(
    radios: Annotated[Radios, Depends()],
    radio_downloads: Annotated[RadioDownloads, Depends(get_radio_downloads)],
) -> dict:
    # Every radio is emptied first; the librarian then trashes the songs the radios brought, playlists stay
    player_ids: list[str] = [radio.player_id for radio in await radios.get_all_radios()]
    return {"id": await radio_downloads.request_radio_songs_purge(player_ids)}


@router.get("/api/radio-songs/purge")
async def get_radio_songs_purge_status(radio_downloads: Annotated[RadioDownloads, Depends(get_radio_downloads)]) -> dict | None:
    return radio_downloads.get_radio_songs_purge_status()

# endregion
