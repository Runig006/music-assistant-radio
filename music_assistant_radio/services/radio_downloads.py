import asyncio
import json
import logging
import os
import time
import uuid
from pathlib import Path

import httpx2
from fastapi import Request

from music_assistant_radio.models.download_job import DownloadJob
from music_assistant_radio.services.inbox_watcher import InboxWatcher
from music_assistant_radio.services.live_updates import LiveUpdates
from music_assistant_radio.services.music_assistant import MusicAssistant
from music_assistant_radio.services.music_assistant_events import MusicAssistantEvents
from music_assistant_radio.services.youtube import YouTube
from music_assistant_radio.settings import Settings, get_settings

log: logging.Logger = logging.getLogger(__name__)
# Songs downloaded ahead of the one playing: the next one waits while the queue holds this many after it
DOWNLOAD_AHEAD: int = 3
# Seconds to wait for the librarian to answer a download with a receipt
RECEIPT_TIMEOUT: int = 900


def is_download_job_running(job: DownloadJob) -> bool:
    return job.task is not None and not job.task.done()


def cancel_download_job(job: DownloadJob) -> None:
    if is_download_job_running(job):
        job.task.cancel()


class RadioDownloads:
    # One per process, made by the lifespan in app.py: the download jobs of the radios and the purge request.
    # Every song goes to Music Assistant when it is ready, and the job plays it in the radio's queue
    def __init__(
        self,
        http_client: httpx2.AsyncClient,
        live_updates: LiveUpdates,
        music_assistant_events: MusicAssistantEvents,
        inbox_watcher: InboxWatcher,
    ) -> None:
        self.http_client: httpx2.AsyncClient = http_client
        self.live_updates: LiveUpdates = live_updates
        self.music_assistant_events: MusicAssistantEvents = music_assistant_events
        self.inbox_watcher: InboxWatcher = inbox_watcher
        self.settings: Settings = get_settings()
        self.youtube: YouTube = YouTube(self.settings)
        self.jobs: dict[int, DownloadJob] = {}
        self.purge_id: str | None = None
        # Waits for the librarian to answer the purge, to tell the browsers
        self.purge_task: asyncio.Task | None = None

    # region Downloads

    def add_radio_tracks(self, radio_id: int, player_id: str, tracks: list[dict]) -> None:
        # A radio already downloading gets the songs after the ones it still has to download
        if radio_id in self.jobs and is_download_job_running(self.jobs[radio_id]):
            self.jobs[radio_id].pending.extend(tracks)
            return
        job: DownloadJob = DownloadJob(radio_id, player_id, list(tracks))
        job.task = asyncio.create_task(self.run_job(job))
        self.jobs[radio_id] = job

    def stop_radio_download(self, radio_id: int) -> None:
        # A radio without a job has nothing to stop
        if radio_id in self.jobs:
            cancel_download_job(self.jobs.pop(radio_id))

    def get_radio_download_status(self, radio_id: int) -> dict | None:
        # None for a radio that has had no download since the server started
        if radio_id not in self.jobs:
            return None
        job: DownloadJob = self.jobs[radio_id]
        total: int = len(job.pending) + job.done + len(job.failed)
        if job.current is not None:
            total += 1
        return {
            "running": is_download_job_running(job),
            "total": total,
            "done": job.done,
            "failed": len(job.failed),
            "current": job.current,
            "error": job.error,
        }

    async def run_job(self, job: DownloadJob) -> None:
        music_assistant: MusicAssistant = MusicAssistant(self.settings, self.http_client)
        try:
            while len(job.pending) > 0:
                # Download only a few songs ahead of the one playing
                await self.wait_until_queue_needs_more(music_assistant, job.player_id)
                track: dict = job.pending.pop(0)
                job.current = track
                self.live_updates.notify("radios")
                try:
                    uri: str = await self.prepare_track(music_assistant, track)
                except Exception as error:
                    log.warning("%s failed: %s", track["id"], error)
                    job.failed.append({"id": track["id"], "title": track["title"], "error": str(error)[:300]})
                    job.current = None
                    self.live_updates.notify("radios")
                    continue
                await music_assistant.play_media(job.player_id, uri, await self.get_play_option(music_assistant, job.player_id))
                job.done += 1
                job.current = None
                self.live_updates.notify("radios")
        except Exception as error:
            log.exception("Download for radio %s stopped", job.radio_id)
            job.error = str(error)
        finally:
            job.current = None
            self.live_updates.notify("radios")

    async def prepare_track(self, music_assistant: MusicAssistant, track: dict) -> str:
        # Downloads the song, waits for the librarian and then for Music Assistant to have it; returns its uri
        song: dict = await asyncio.to_thread(self.youtube.download_track, track)
        receipt: dict = await self.wait_for_receipt(track["id"])
        if receipt["status"] == "review":
            raise RuntimeError(f"The librarian sent '{song['title']}' to review")
        mbid: str = receipt["mbid"] or ""
        title: str = receipt.get("title") or song["title"]
        return await music_assistant.wait_for_song(mbid, title, song["duration"])

    async def get_play_option(self, music_assistant: MusicAssistant, player_id: str) -> str:
        # A radio that is not playing starts with the song; a playing or paused one gets it at the end,
        # so a radio paused by hand stays paused
        queue: dict = await music_assistant.get_queue(player_id)
        if queue["state"] == "idle":
            return "play"
        return "add"

    async def wait_for_receipt(self, video_id: str) -> dict:
        # The librarian answers every download with a receipt; it is read once and then removed
        path: Path = self.youtube.receipts_dir / f"{video_id}.json"
        try:
            await self.inbox_watcher.wait_for_file(path, RECEIPT_TIMEOUT)
        except TimeoutError:
            raise RuntimeError(f"The librarian did not answer for {video_id} in {RECEIPT_TIMEOUT} s")
        receipt: dict = json.loads(path.read_text(encoding="utf-8"))
        path.unlink(missing_ok=True)
        return receipt

    async def wait_until_queue_needs_more(self, music_assistant: MusicAssistant, player_id: str) -> None:
        # Looked at again only when Music Assistant says the queue moved (a song ended, one was removed)
        while True:
            queue_changed: asyncio.Future = self.music_assistant_events.expect_queue_change(player_id)
            try:
                if await self.queue_needs_more(music_assistant, player_id):
                    return
                await queue_changed
            finally:
                self.music_assistant_events.forget_queue_waiter(player_id, queue_changed)

    async def queue_needs_more(self, music_assistant: MusicAssistant, player_id: str) -> bool:
        queue: dict = await music_assistant.get_queue(player_id)
        current_index: int | None = queue["current_index"]
        if current_index is None:
            # Nothing has played yet
            current_index = -1
        return queue["items"] - current_index - 1 < DOWNLOAD_AHEAD

    # endregion

    # region Purge

    async def request_radio_songs_purge(self, player_ids: list[str]) -> str:
        # Stops every download and empties the queues, then asks the librarian to trash the radio songs
        for job in self.jobs.values():
            cancel_download_job(job)
        self.jobs.clear()
        music_assistant: MusicAssistant = MusicAssistant(self.settings, self.http_client)
        for player_id in player_ids:
            await music_assistant.clear_queue(player_id)
        requests_dir: Path = self.youtube.requests_dir
        requests_dir.mkdir(parents=True, exist_ok=True)
        for old_done in requests_dir.glob("*.done"):
            old_done.unlink(missing_ok=True)
        self.purge_id = uuid.uuid4().hex
        # Written under another name first, so the librarian never reads half a request
        partial: Path = requests_dir / f".{self.purge_id}.tmp"
        partial.write_text(json.dumps({"requested": time.time()}), encoding="utf-8")
        os.replace(partial, requests_dir / f"{self.purge_id}.json")
        log.info("Asked the librarian to remove the radio songs (%s)", self.purge_id)
        if self.purge_task is not None:
            self.purge_task.cancel()
        self.purge_task = asyncio.create_task(self.announce_purge_done(self.purge_id))
        self.live_updates.notify("purge")
        return self.purge_id

    async def announce_purge_done(self, purge_id: str) -> None:
        await self.inbox_watcher.wait_for_file(self.youtube.requests_dir / f"{purge_id}.done", None)
        self.live_updates.notify("purge")

    def get_radio_songs_purge_status(self) -> dict | None:
        # None when no purge was asked since the server started
        if self.purge_id is None:
            return None
        done: Path = self.youtube.requests_dir / f"{self.purge_id}.done"
        if not done.exists():
            return {"done": False}
        # The librarian writes it under another name and renames it, so it is never read half written
        answer: dict = json.loads(done.read_text(encoding="utf-8"))
        return answer | {"done": True}

    # endregion

    # region Leftovers

    def remove_leftovers(self) -> None:
        self.youtube.remove_leftovers()

    # endregion


def get_radio_downloads(request: Request) -> RadioDownloads:
    # Created by the lifespan in app.py, shared by every request
    return request.state.radio_downloads
