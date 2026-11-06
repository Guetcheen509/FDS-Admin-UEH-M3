from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import InvalidRequestError


def register_exception_handlers(app: FastAPI) -> None:
    """Le SEUL endroit qui traduit une exception de domaine en réponse HTTP —
    les routeurs de api/ ne font jamais de try/except pour cela."""

    @app.exception_handler(InvalidRequestError)
    async def handle_invalid_request(request: Request, exc: InvalidRequestError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": exc.message})
