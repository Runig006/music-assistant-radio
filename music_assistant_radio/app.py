import importlib
import pkgutil
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from types import ModuleType

import httpx2
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from starlette.exceptions import HTTPException

from music_assistant_radio import controllers
from music_assistant_radio.exception_handlers.global_exception_handler import global_exception_handler
from music_assistant_radio.settings import Settings, get_settings

# The Vue app, built by the Docker image into frontend/dist next to the package
FRONTEND_DIR: Path = Path(__file__).resolve().parent.parent / "frontend" / "dist"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[dict]:
    # What every request shares, reached through request.state: one HTTP client and one database engine
    settings: Settings = get_settings()
    # MariaDB drops idle connections, pre_ping replaces them before they are used
    engine: AsyncEngine = create_async_engine(settings.get_database_url("mysql+asyncmy"), pool_pre_ping=True)
    async with httpx2.AsyncClient(timeout=30) as http_client:
        yield {"http_client": http_client, "engine": engine}
    await engine.dispose()


app: FastAPI = FastAPI(title="Music Assistant Radio", lifespan=lifespan)
# FastAPI brings its own handlers for HTTPException and RequestValidationError, which win over the one
# for Exception: they have to be replaced one by one
for exception_class in (HTTPException, RequestValidationError, Exception):
    app.add_exception_handler(exception_class, global_exception_handler)

# Each controller module defines a router with its routes: including it here is what registers them
for module_info in pkgutil.iter_modules(controllers.__path__):
    module: ModuleType = importlib.import_module(f"{controllers.__name__}.{module_info.name}")
    app.include_router(module.router)

# Mounted last, so every /api route is matched before it. check_dir=False: while developing Vite serves
# the app and the API starts without a build
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True, check_dir=False), name="frontend")
