"""Tableau de bord du service (US-020)."""

from fastapi import APIRouter, BackgroundTasks, Depends

from app.api.v1.deps import get_current_user, get_request_repository
from app.api.v1.dto.dto_dashboard import DashboardItemResponse, DashboardResponse
from app.api.v1.requests import expire_and_notify
from app.bll import bll_dashboard
from app.dal.dal_email import get_email_sender
from app.dal.dal_requests import RequestRepository

router = APIRouter(tags=["tableau de bord"])


def _item(view) -> DashboardItemResponse:
    r = view.request
    return DashboardItemResponse(
        id=r.id,
        ticket=r.ticket,
        student_name=f"{view.student_first_name} {view.student_last_name}",
        document_type=view.document_type_label,
        status=r.status.value,
        submitted_at=r.submitted_at,
        expected_expiry_at=r.expected_expiry_at,
    )


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    background: BackgroundTasks,
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    board = bll_dashboard.build_dashboard(repo, user)  # 403 avant toute écriture
    if expire_and_notify(background, sender, repo):
        board = bll_dashboard.build_dashboard(repo, user)
    return DashboardResponse(
        total=board.total,
        by_status={status.value: count for status, count in board.by_status.items()},
        last_7_days=board.last_7_days,
        last_30_days=board.last_30_days,
        average_days_to_ready=board.average_days_to_ready,
        blocked=[_item(v) for v in board.blocked],
        to_take=[_item(v) for v in board.to_take],
    )
