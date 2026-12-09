import asyncio
import json
import logging

from websockets.asyncio.client import ClientConnection, connect

from music_assistant_radio.services.live_updates import LiveUpdates
from music_assistant_radio.settings import Settings

log: logging.Logger = logging.getLogger(__name__)
# Seconds before the first try to connect again after Music Assistant dropped the connection; it doubles on
# every failed try, up to the maximum
RECONNECT_DELAY: float = 1
RECONNECT_MAX_DELAY: float = 30
# Fields that change on every tick while a song plays; a player or a queue that only changed these has nothing new
TICKING_FIELDS: set[str] = {"elapsed_time", "elapsed_time_last_updated"}
PLAYER_EVENTS: set[str] = {"player_added", "player_updated", "player_removed"}
QUEUE_EVENTS: set[str] = {"queue_added", "queue_updated", "queue_items_updated", "queue_time_updated"}


def strip_ticking_fields(data: object) -> object:
    # The object without what changes on every tick, also inside current_media and current_item
    if isinstance(data, dict):
        return {key: strip_ticking_fields(value) for key, value in data.items() if key not in TICKING_FIELDS}
    return data


class MusicAssistantEvents:
    # One per process, made by the lifespan in app.py: a single connection to the websocket of Music
    # Assistant, which pushes every change of its players and queues. The browsers are told through
    # LiveUpdates, and the download jobs wait here for their queue to move
    def __init__(self, settings: Settings, live_updates: LiveUpdates) -> None:
        base_url: str = settings.ma_url.rstrip("/")
        self.url: str = base_url.replace("https://", "wss://", 1).replace("http://", "ws://", 1) + "/ws"
        self.token: str = settings.ma_token
        self.live_updates: LiveUpdates = live_updates
        self.task: asyncio.Task | None = None
        # What each player and queue looked like at its last event, without the ticking fields
        self.last_seen: dict[str, object] = {}
        self.queue_waiters: dict[str, list[asyncio.Future]] = {}

    # region Connection

    def start(self) -> None:
        self.task = asyncio.create_task(self.run())

    async def stop(self) -> None:
        if self.task is not None:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

    async def run(self) -> None:
        delay: float = RECONNECT_DELAY
        while True:
            try:
                async with connect(self.url, max_size=None) as websocket:
                    await self.authenticate(websocket)
                    log.info("Connected to the events of Music Assistant")
                    delay = RECONNECT_DELAY
                    self.on_connected()
                    async for raw_message in websocket:
                        self.handle_message(json.loads(raw_message))
            except asyncio.CancelledError:
                raise
            except Exception as error:
                log.warning("Events of Music Assistant lost, trying again in %s s: %s", delay, error)
            await asyncio.sleep(delay)
            delay = min(delay * 2, RECONNECT_MAX_DELAY)

    async def authenticate(self, websocket: ClientConnection) -> None:
        # Music Assistant greets with its server info, then wants the token; the events start once it is accepted
        await websocket.recv()
        await websocket.send(json.dumps({"command": "auth", "args": {"token": self.token}, "message_id": "auth"}))
        while True:
            answer: dict = json.loads(await websocket.recv())
            if answer.get("message_id") != "auth":
                continue
            if "error_code" in answer:
                raise RuntimeError(f"Music Assistant refused the token: {answer['error_code']} {answer.get('details')}")
            return

    def on_connected(self) -> None:
        # Whatever changed while there was no connection is unknown: everything is read again
        self.last_seen.clear()
        self.live_updates.notify("radios", "speakers")
        for queue_id in list(self.queue_waiters):
            self.wake_queue_waiters(queue_id)

    # endregion

    # region Events

    def handle_message(self, message: dict) -> None:
        event: str | None = message.get("event")
        object_id: str | None = message.get("object_id")
        if event is None or object_id is None:
            return
        if event in PLAYER_EVENTS:
            if self.has_changed(event, f"player:{object_id}", message.get("data")):
                self.live_updates.notify("radios", "speakers")
        elif event in QUEUE_EVENTS:
            if self.has_changed(event, f"queue:{object_id}", message.get("data")):
                self.live_updates.notify("radios", f"queue:{object_id}")
                self.wake_queue_waiters(object_id)

    def has_changed(self, event: str, key: str, data: object) -> bool:
        # An update that only moved the clock is no change; anything else is
        if event.endswith("_removed"):
            self.last_seen.pop(key, None)
            return True
        if event == "queue_time_updated" or not isinstance(data, dict):
            # A jump in the song (a seek), or an event without the object: always news
            return True
        seen: object = strip_ticking_fields(data)
        if self.last_seen.get(key) == seen:
            return False
        self.last_seen[key] = seen
        return True

    # endregion

    # region Queue waiters

    def expect_queue_change(self, queue_id: str) -> asyncio.Future:
        # Resolved by the next change of the queue, or by a reconnection. Asked for before looking at the
        # queue, so a change in between is not missed; the caller hands it to forget_queue_waiter when done
        future: asyncio.Future = asyncio.get_running_loop().create_future()
        self.queue_waiters.setdefault(queue_id, []).append(future)
        return future

    def forget_queue_waiter(self, queue_id: str, future: asyncio.Future) -> None:
        waiters: list[asyncio.Future] = self.queue_waiters.get(queue_id, [])
        if future in waiters:
            waiters.remove(future)
        if len(waiters) == 0:
            self.queue_waiters.pop(queue_id, None)

    def wake_queue_waiters(self, queue_id: str) -> None:
        for future in self.queue_waiters.pop(queue_id, []):
            if not future.done():
                future.set_result(None)

    # endregion
