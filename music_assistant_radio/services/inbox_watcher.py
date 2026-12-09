import asyncio
import logging
from pathlib import Path

from watchfiles import Change, awatch

log: logging.Logger = logging.getLogger(__name__)
# Milliseconds watchfiles gathers file events before handing them over; the librarian writes one file at a time
WATCH_DEBOUNCE_MS: int = 50


class InboxWatcher:
    # One per process, made by the lifespan in app.py: follows with inotify the folders the librarian answers
    # in (receipts of downloads, answers to purge requests). Nothing reads them in a loop: whoever waits
    # for a file gets a future that the watcher resolves when the file shows up
    def __init__(self, folders: list[Path]) -> None:
        self.folders: list[Path] = folders
        self.waiters: dict[Path, list[asyncio.Future]] = {}
        self.stop_event: asyncio.Event = asyncio.Event()
        self.task: asyncio.Task | None = None

    def start(self) -> None:
        for folder in self.folders:
            folder.mkdir(parents=True, exist_ok=True)
        self.task = asyncio.create_task(self.run())

    async def stop(self) -> None:
        self.stop_event.set()
        if self.task is not None:
            await self.task

    async def run(self) -> None:
        # The librarian writes under a temporary name and renames: the file appears whole, as an added one
        async for changes in awatch(*self.folders, debounce=WATCH_DEBOUNCE_MS, recursive=False, stop_event=self.stop_event):
            for change, raw_path in changes:
                if change == Change.added:
                    self.resolve_waiters(Path(raw_path))

    async def wait_for_file(self, path: Path, timeout: float | None) -> None:
        # Returns when the file is there; TimeoutError after timeout seconds (None waits for ever). The
        # waiter is registered before looking, so a file written in between is not missed
        future: asyncio.Future = asyncio.get_running_loop().create_future()
        self.waiters.setdefault(path, []).append(future)
        try:
            if path.exists():
                return
            async with asyncio.timeout(timeout):
                await future
        finally:
            self.forget_waiter(path, future)

    def forget_waiter(self, path: Path, future: asyncio.Future) -> None:
        waiters: list[asyncio.Future] = self.waiters.get(path, [])
        if future in waiters:
            waiters.remove(future)
        if len(waiters) == 0:
            self.waiters.pop(path, None)

    def resolve_waiters(self, path: Path) -> None:
        for future in self.waiters.pop(path, []):
            if not future.done():
                future.set_result(None)
