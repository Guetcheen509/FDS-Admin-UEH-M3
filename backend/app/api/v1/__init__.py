from fastapi import APIRouter

from app.api.v1 import health

router = APIRouter()

# Incluez ici le routeur de chaque ressource à mesure qu'il est construit.
router.include_router(health.router)
