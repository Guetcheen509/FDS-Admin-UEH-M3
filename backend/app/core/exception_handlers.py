from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import ConflictError, InvalidRequestError, RequestNotFoundError, TransitionNotAllowedError


def register_exception_handlers(app: FastAPI) -> None:
    """Le SEUL endroit qui traduit une exception de domaine en réponse HTTP —
    les routeurs de api/ ne font jamais de try/except pour cela."""

    @app.exception_handler(InvalidRequestError)
    async def handle_invalid_request(request: Request, exc: InvalidRequestError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": exc.message})

    @app.exception_handler(RequestNotFoundError)
    async def handle_not_found(request: Request, exc: RequestNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.message})

    @app.exception_handler(TransitionNotAllowedError)
    async def handle_transition(request: Request, exc: TransitionNotAllowedError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": exc.message})

    @app.exception_handler(ConflictError)
    async def handle_conflict(request: Request, exc: ConflictError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": exc.message})

