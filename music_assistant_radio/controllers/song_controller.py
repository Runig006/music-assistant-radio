from typing import Annotated

from fastapi import APIRouter, Depends, Query

from music_assistant_radio.services.music_assistant import MusicAssistant

router: APIRouter = APIRouter()


# region Songs

@router.get("/api/songs")
async def search_songs(
    music_assistant: Annotated[MusicAssistant, Depends()],
    query: Annotated[str, Query(min_length=2, max_length=200)],
) -> list[dict]:
    # The tracks as Music Assistant has them: the uri of one is what POST /api/radios/{radio_id}/play takes
    return await music_assistant.search_songs(query)

# endregion
