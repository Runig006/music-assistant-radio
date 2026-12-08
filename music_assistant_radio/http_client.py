import httpx2
from fastapi import Request


def get_http_client(request: Request) -> httpx2.AsyncClient:
    # Created and closed by the lifespan in app.py, shared by every request
    return request.state.http_client
