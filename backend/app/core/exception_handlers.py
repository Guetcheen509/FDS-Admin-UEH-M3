from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    AccountLockedError,
    AttachmentDeletedError,
    AttachmentNotFoundError,
    AuthenticationError,
    ConflictError,
    CronNotConfiguredError,
    CronTokenInvalidError,
    DocumentTypeMissingError,
    ForbiddenError,
    InvalidResetTokenError,
    InvalidRequestError,
    RequestNotFoundError,
    TransitionNotAllowedError,
)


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

    @app.exception_handler(AuthenticationError)
    async def handle_authentication(request: Request, exc: AuthenticationError) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": exc.message}, headers={"WWW-Authenticate": "Bearer"})

    @app.exception_handler(AccountLockedError)
    async def handle_locked(request: Request, exc: AccountLockedError) -> JSONResponse:
        return JSONResponse(status_code=423, content={"detail": exc.message})

    @app.exception_handler(ForbiddenError)
    async def handle_forbidden(request: Request, exc: ForbiddenError) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": exc.message})

    @app.exception_handler(InvalidResetTokenError)
    async def handle_invalid_reset_token(request: Request, exc: InvalidResetTokenError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": exc.message})

    @app.exception_handler(CronTokenInvalidError)
    async def handle_cron_token(request: Request, exc: CronTokenInvalidError) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": exc.message})

    @app.exception_handler(CronNotConfiguredError)
    async def handle_cron_not_configured(request: Request, exc: CronNotConfiguredError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": exc.message})

    @app.exception_handler(DocumentTypeMissingError)
    async def handle_document_type_missing(request: Request, exc: DocumentTypeMissingError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.message})

    @app.exception_handler(AttachmentNotFoundError)
    async def handle_attachment_not_found(request: Request, exc: AttachmentNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.message})

    @app.exception_handler(AttachmentDeletedError)
    async def handle_attachment_deleted(request: Request, exc: AttachmentDeletedError) -> JSONResponse:
        return JSONResponse(status_code=410, content={"detail": exc.message})
