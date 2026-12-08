from collections.abc import AsyncIterator

from fastapi import Request
from sqlmodel.ext.asyncio.session import AsyncSession


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    # One session per request, on the engine the lifespan in app.py creates
    # expire_on_commit=False: in async an expired attribute cannot be reloaded implicitly
    async with AsyncSession(request.state.engine, expire_on_commit=False) as session:
        yield session
