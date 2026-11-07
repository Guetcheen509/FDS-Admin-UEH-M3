"""Statistiques et rapports du responsable (US-025, PRD capacité 18 ; refinement Q4).

Période (jours d'Haïti, sur la date de soumission) et type, par les critères de la file
(`bll_search`, US-018). Les archives sont comptées. Le rapport CSV ne contient aucun nom
ni e-mail : ticket, type, statut et dates seulement.
"""

import csv
import io
from dataclasses import dataclass
from datetime import UTC, datetime

from app.bll import bll_dashboard, bll_ratings, bll_search
from app.bll.bll_access import require_role
from app.dal.dal_ratings import RatingRepository
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus, Role
from app.entities.ent_request import RequestView, User

STATUS_LABELS = {
    RequestStatus.SOUMISE: "Soumise",
    RequestStatus.RECUE: "Reçue",
    RequestStatus.EN_TRAITEMENT: "En traitement",
    RequestStatus.PRETE: "Prête",
    RequestStatus.REMISE: "Remise",
    RequestStatus.REJETEE: "Rejetée",
    RequestStatus.ANNULEE: "Annulée",
    RequestStatus.EXPIREE: "Expirée",
}


@dataclass(frozen=True)
class Statistics:
    total: int
    by_status: dict[RequestStatus, int]
    average_days_to_ready: float | None
    late: int
    ratings: int
    satisfied_percent: float | None
    views: list[RequestView]
    ready_at: dict[int, datetime]


def is_late(view: RequestView, now: datetime) -> bool:
    """En retard : expirée, ou reçue / en traitement au-delà de son échéance (bloquée, US-020)."""
    status = view.request.status
    if status is RequestStatus.EXPIREE:
        return True
    return status in bll_dashboard.IN_PROGRESS and view.request.expected_expiry_at <= now


def satisfied_percent(scores: list) -> float | None:
    if not scores:
        return None
    return round(100 * sum(1 for r in scores if bll_ratings.is_satisfied(r)) / len(scores), 1)


def require_access(actor: User) -> None:
    """Statistiques : responsable seulement (403)."""
    require_role(actor, Role.RESPONSABLE)


def build_statistics(
    repo: RequestRepository,
    ratings: RatingRepository,
    actor: User,
    filters: bll_search.RequestFilters,
    now: datetime | None = None,
) -> Statistics:
    require_access(actor)
    at = (now or datetime.now(UTC)).astimezone(UTC)
    views = bll_search.apply(repo.list_views(), filters)
    ids = {v.request.id for v in views}
    by_status = {status: 0 for status in RequestStatus}
    for view in views:
        by_status[view.request.status] += 1
    ready_at = {i: d for i, d in repo.first_entered(RequestStatus.PRETE).items() if i in ids}
    scores = [r for r in ratings.all() if r.request_id in ids]
    return Statistics(
        total=len(views),
        by_status=by_status,
        average_days_to_ready=bll_dashboard.average_days({v.request.id: v.request.submitted_at for v in views}, ready_at),
        late=sum(1 for v in views if is_late(v, at)),
        ratings=len(scores),
        satisfied_percent=satisfied_percent(scores),
        views=views,
        ready_at=ready_at,
    )


def _day(value: datetime | None) -> str:
    return value.astimezone(bll_search.HAITI).strftime("%Y-%m-%d %H:%M") if value else ""


def _number(value: float | None) -> str:
    return "" if value is None else str(value).replace(".", ",")


def to_csv(stats: Statistics) -> str:
    """Le rapport, lisible par un tableur français : `;`, virgule décimale, UTF-8 avec BOM."""
    out = io.StringIO()
    out.write("\ufeff")
    writer = csv.writer(out, delimiter=";", lineterminator="\r\n")
    writer.writerow(["Indicateur", "Valeur"])
    writer.writerow(["Demandes", stats.total])
    for status, count in stats.by_status.items():
        writer.writerow([f"Statut : {STATUS_LABELS[status]}", count])
    writer.writerow(["Délai moyen jusqu'à Prête (jours)", _number(stats.average_days_to_ready)])
    writer.writerow(["Demandes en retard", stats.late])
    writer.writerow(["Évaluations", stats.ratings])
    writer.writerow(["Étudiants satisfaits (%)", _number(stats.satisfied_percent)])
    writer.writerow([])
    writer.writerow(["Ticket", "Type de document", "Statut", "Soumise le", "Prête le"])
    for view in sorted(stats.views, key=lambda v: v.request.submitted_at):
        r = view.request
        writer.writerow([r.ticket, view.document_type_label, STATUS_LABELS[r.status], _day(r.submitted_at), _day(stats.ready_at.get(r.id))])
    return out.getvalue()
