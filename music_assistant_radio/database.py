from collections.abc import Iterator

from fastapi import Request
from sqlmodel import Session


def get_session(request: Request) -> Iterator[Session]:
    # One session per request, on the engine the lifespan in app.py creates
    with Session(request.state.engine) as session:
        yield session
