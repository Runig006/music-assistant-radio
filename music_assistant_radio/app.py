import importlib
import pkgutil
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from types import ModuleType

import httpx2
from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from starlette.exceptions import HTTPException

from music_assistant_radio import controllers
from music_assistant_radio.exception_handlers.global_exception_handler import global_exception_handler
from music_assistant_radio.services.inbox_watcher import InboxWatcher
from music_assistant_radio.services.live_updates import LiveUpdates
from music_assistant_radio.services.music_assistant_events import MusicAssistantEvents
from music_assistant_radio.services.radio_downloads import RadioDownloads
from music_assistant_radio.services.youtube import YouTube
from music_assistant_radio.settings import Settings, get_settings

# The Vue app, built by the Docker image into frontend/dist next to the package
FRONTEND_DIR: Path = Path(__file__).resolve().parent.parent / "frontend" / "dist"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[dict]:
    # What every request shares, reached through request.state: one HTTP client, one database engine, the
    # radio downloads and the browsers following the app live
    settings: Settings = get_settings()
    # MariaDB drops idle connections, pre_ping replaces them before they are used
    engine: AsyncEngine = create_async_engine(settings.get_database_url("mysql+asyncmy"), pool_pre_ping=True)
    live_updates: LiveUpdates = LiveUpdates()
    music_assistant_events: MusicAssistantEvents = MusicAssistantEvents(settings, live_updates)
    youtube: YouTube = YouTube(settings)
    inbox_watcher: InboxWatcher = InboxWatcher([youtube.receipts_dir, youtube.requests_dir])
    async with httpx2.AsyncClient(timeout=30) as http_client:
        radio_downloads: RadioDownloads = RadioDownloads(http_client, live_updates, music_assistant_events, inbox_watcher)
        radio_downloads.remove_leftovers()
        inbox_watcher.start()
        music_assistant_events.start()
        try:
            yield {
                "http_client": http_client,
                "engine": engine,
                "radio_downloads": radio_downloads,
                "live_updates": live_updates,
            }
        finally:
            await music_assistant_events.stop()
            await inbox_watcher.stop()
    await engine.dispose()


app: FastAPI = FastAPI(title="Music Assistant Radio", lifespan=lifespan)
# FastAPI brings its own handlers for HTTPException and RequestValidationError, which win over the one
# for Exception: they have to be replaced one by one
for exception_class in (HTTPException, RequestValidationError, Exception):
    app.add_exception_handler(exception_class, global_exception_handler)


@app.middleware("http")
async def notify_changes(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    # What the app keeps itself (names, which speaker is in which radio) changes only through the API: after
    # every change that worked, the browsers read radios and speakers again. What Music Assistant changes
    # comes through its own events
    response: Response = await call_next(request)
    is_change: bool = request.method in ("POST", "PUT", "PATCH", "DELETE") and request.url.path.startswith("/api/")
    if is_change and response.status_code < 400:
        request.state.live_updates.notify("radios", "speakers")
    return response


# Each controller module defines a router with its routes: including it here is what registers them
for module_info in pkgutil.iter_modules(controllers.__path__):
    module: ModuleType = importlib.import_module(f"{controllers.__name__}.{module_info.name}")
    app.include_router(module.router)

# Mounted last, so every /api route is matched before it. check_dir=False: while developing Vite serves
# the app and the API starts without a build
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True, check_dir=False), name="frontend")
