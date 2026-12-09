from fastapi import APIRouter, WebSocket

from music_assistant_radio.services.live_updates import LiveUpdates

router: APIRouter = APIRouter()


# region Live updates

@router.websocket("/api/live")
async def follow_live_updates(websocket: WebSocket) -> None:
    # The browser is told here what changed, and reads it again from the API
    live_updates: LiveUpdates = websocket.state.live_updates
    await live_updates.serve(websocket)

# endregion
