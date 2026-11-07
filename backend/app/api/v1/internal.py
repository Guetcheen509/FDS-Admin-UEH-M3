"""Routes appelées par la tâche quotidienne GitHub Actions, pas par un utilisateur (US-017)."""

from fastapi import APIRouter, BackgroundTasks, Depends, Header

from app.api.v1.deps import get_request_repository
from app.api.v1.requests import expire_and_notify
from app.bll import bll_cron
from app.core.config import settings
from app.dal.dal_email import get_email_sender
from app.dal.dal_requests import RequestRepository

router = APIRouter(prefix="/internal", tags=["tâches planifiées"], include_in_schema=False)


@router.post("/expire")
def expire(
    background: BackgroundTasks,
    x_cron_token: str | None = Header(default=None),
    repo: RequestRepository = Depends(get_request_repository),
    sender=Depends(get_email_sender),
):
    bll_cron.check_cron_token(x_cron_token, settings.cron_token)
    return {"expired": expire_and_notify(background, sender, repo)}
