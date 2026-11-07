"""Tableau de bord du service (US-020, PRD capacité 13 ; epic-004-refinement.md Q2, Q3).

Bloquée : une demande Reçue ou En traitement dont l'échéance (soumission + délai du type)
est dépassée. À prendre en charge : une demande Soumise qui expire dans moins de 48 h.
"""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.bll.bll_access import STAFF, require_role
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus
from app.entities.ent_request import RequestView, User

IN_PROGRESS = (RequestStatus.RECUE, RequestStatus.EN_TRAITEMENT)
SOON = timedelta(hours=48)


@dataclass(frozen=True)
class Dashboard:
    total: int
    by_status: dict[RequestStatus, int]
    last_7_days: int
    last_30_days: int
    average_days_to_ready: float | None
    blocked: list[RequestView]
    to_take: list[RequestView]


def average_days(starts: dict[int, datetime], ends: dict[int, datetime]) -> float | None:
    durations = [(ends[i] - starts[i]).total_seconds() / 86400 for i in ends if i in starts]
    return round(sum(durations) / len(durations), 1) if durations else None


def build_dashboard(repo: RequestRepository, actor: User, now: datetime | None = None) -> Dashboard:
    """Les chiffres du service, les mêmes pour l'agent et le responsable."""
    require_role(actor, *STAFF)
    at = (now or datetime.now(UTC)).astimezone(UTC)
    views = repo.list_views()
    by_status = {status: 0 for status in RequestStatus}
    for view in views:
        by_status[view.request.status] += 1
    submitted = {v.request.id: v.request.submitted_at for v in views}
    blocked = [v for v in views if v.request.status in IN_PROGRESS and v.request.expected_expiry_at <= at]
    to_take = [
        v for v in views if v.request.status is RequestStatus.SOUMISE and v.request.expected_expiry_at - at < SOON
    ]
    return Dashboard(
        total=len(views),
        by_status=by_status,
        last_7_days=sum(1 for v in views if at - v.request.submitted_at <= timedelta(days=7)),
        last_30_days=sum(1 for v in views if at - v.request.submitted_at <= timedelta(days=30)),
        average_days_to_ready=average_days(submitted, repo.first_entered(RequestStatus.PRETE)),
        blocked=sorted(blocked, key=lambda v: v.request.expected_expiry_at),
        to_take=sorted(to_take, key=lambda v: v.request.expected_expiry_at),
    )
