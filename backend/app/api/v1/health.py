from fastapi import APIRouter

from app.api.v1.dto.dto_health import HealthResponse

router = APIRouter(tags=["santé"])


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """Indique que l'API répond. Sert au frontend, au contrôle de santé de
    Render et au réveil de l'API avant une démonstration."""
    return HealthResponse(status="ok")
