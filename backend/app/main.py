from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import v1
from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import HTTPRequestContextMiddleware

configure_logging(settings.log_level, settings.environment)

# Documentation OpenAPI désactivée en production (SOLUTION_DESIGN.md §4).
docs_url = None if settings.is_production else "/docs"
openapi_url = None if settings.is_production else "/openapi.json"

app = FastAPI(title="FDS Admin API", docs_url=docs_url, redoc_url=None, openapi_url=openapi_url)
app.add_middleware(HTTPRequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_exception_handlers(app)

app.include_router(v1.router, prefix="/api/v1")
