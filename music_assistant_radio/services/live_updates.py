import asyncio
import logging

from fastapi import Request, WebSocket, WebSocketDisconnect

log: logging.Logger = logging.getLogger(__name__)
# Seconds a change waits for the ones right behind it: Music Assistant sends a burst of events for one
# action (a song starts: queue, group and every member), and the browsers read the data once for all of them
GATHER_DELAY: float = 0.15


class LiveUpdates:
    # One per process, made by the lifespan in app.py: the browsers connected to /api/live and what they are
    # told. They get the topics that changed, never the data, and read the data again from the API.
    # Topics: "radios", "speakers", "purge" and "queue:<queue_id>"
    def __init__(self) -> None:
        self.clients: set[WebSocket] = set()
        self.pending_topics: set[str] = set()
        self.send_task: asyncio.Task | None = None

    async def serve(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.clients.add(websocket)
        try:
            # The browser sends nothing: this only notices it leaving
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            pass
        finally:
            self.clients.discard(websocket)

    def notify(self, *topics: str) -> None:
        self.pending_topics.update(topics)
        if self.send_task is None or self.send_task.done():
            self.send_task = asyncio.create_task(self.send_pending_topics())

    async def send_pending_topics(self) -> None:
        await asyncio.sleep(GATHER_DELAY)
        message: dict = {"type": "changed", "topics": sorted(self.pending_topics)}
        self.pending_topics.clear()
        clients: list[WebSocket] = list(self.clients)
        results: list = await asyncio.gather(*[client.send_json(message) for client in clients], return_exceptions=True)
        for client, result in zip(clients, results):
            # A browser that closed without saying goodbye: the next one to notice is the send
            if isinstance(result, Exception):
                self.clients.discard(client)


def get_live_updates(request: Request) -> LiveUpdates:
    # Created by the lifespan in app.py, shared by every request
    return request.state.live_updates
