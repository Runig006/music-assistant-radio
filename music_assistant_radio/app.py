import importlib
import pkgutil
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx2
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from sqlalchemy import Engine
from sqlmodel import create_engine
from starlette.exceptions import HTTPException

from music_assistant_radio import controllers
from music_assistant_radio.exception_handlers.global_exception_handler import global_exception_handler
from music_assistant_radio.settings import Settings, get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[dict]:
    # What every request shares, reached through request.state: one HTTP client and one database engine
    settings: Settings = get_settings()
    # MariaDB drops idle connections, pre_ping replaces them before they are used
    engine: Engine = create_engine(settings.get_database_url(), pool_pre_ping=True)
    async with httpx2.AsyncClient(timeout=30) as http_client:
        yield {"http_client": http_client, "engine": engine}
    engine.dispose()


app: FastAPI = FastAPI(title="Music Assistant Radio", lifespan=lifespan)
# FastAPI brings its own handlers for HTTPException and RequestValidationError, which win over the one
# for Exception: they have to be replaced one by one
for exception_class in (HTTPException, RequestValidationError, Exception):
    app.add_exception_handler(exception_class, global_exception_handler)

# Importing every controller registers its routes
for module in pkgutil.iter_modules(controllers.__path__):
    importlib.import_module(f"{controllers.__name__}.{module.name}")
