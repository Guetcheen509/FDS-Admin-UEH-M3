from fastapi import APIRouter

from app.api.v1 import auth, dashboard, document_types, health, internal, messages, ratings, requests, statistics

router = APIRouter()

# Incluez ici le routeur de chaque ressource à mesure qu'il est construit.
router.include_router(health.router)
router.include_router(requests.router)
router.include_router(auth.router)
router.include_router(internal.router)
router.include_router(dashboard.router)
router.include_router(messages.router)
router.include_router(ratings.router)
router.include_router(statistics.router)
router.include_router(document_types.router)
