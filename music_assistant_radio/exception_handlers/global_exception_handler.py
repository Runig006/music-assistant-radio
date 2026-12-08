from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


async def global_exception_handler(request: Request, error: Exception) -> JSONResponse:
    # Every error leaves the API with the same JSON: {"status_code": 404, "detail": "Radio 3 does not exist"}
    status_code: int
    detail: object
    headers: dict[str, str] | None = None
    if isinstance(error, HTTPException):
        # The ones the services raise (FastAPI's HTTPException inherits from it) and the router's 404/405
        status_code = error.status_code
        detail = error.detail
        headers = error.headers
    elif isinstance(error, RequestValidationError):
        # A request that does not match the route: the detail is the list of fields that fail
        status_code = 422
        detail = error.errors()
    else:
        # Anything else is a bug: uvicorn still logs the traceback, the client gets the error text
        status_code = 500
        detail = f"{type(error).__name__}: {error}"
    return JSONResponse(status_code=status_code, content={"status_code": status_code, "detail": detail}, headers=headers)
