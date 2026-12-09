import asyncio


class DownloadJob:
    # The songs of one radio still to download, what is done, and the task that downloads them
    def __init__(self, radio_id: int, player_id: str, pending: list[dict]) -> None:
        self.radio_id: int = radio_id
        self.player_id: str = player_id
        self.pending: list[dict] = pending
        self.done: int = 0
        self.failed: list[dict] = []
        self.current: dict | None = None
        self.error: str | None = None
        self.task: asyncio.Task[None] | None = None
