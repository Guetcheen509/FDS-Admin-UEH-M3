"""Cycle de vie d'une demande (WS-03) : la machine à états et les lectures du suivi.

La chaîne en avant (US-005), le rejet (US-012) et l'effacement des pièces à
l'entrée d'un statut final (US-014). L'annulation par l'étudiant est dans
bll_requests (US-013) ; l'expiration viendra avec l'epic-004.
"""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.core.exceptions import (
    RejectionReasonRequiredError,
    RejectionReasonTooLongError,
    InvalidStatusFilterError,
    RequestNotFoundError,
    TransitionNotAllowedError,
)
from app.bll import bll_search
from app.bll.bll_access import STAFF, require_role
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import FINAL_STATUSES, PERSONAL_ATTACHMENT_KINDS, RequestStatus, Role
from app.entities.ent_request import Attachment, RequestView, StatusChange, User

NEXT_STATUS: dict[RequestStatus, RequestStatus] = {
    RequestStatus.SOUMISE: RequestStatus.RECUE,
    RequestStatus.RECUE: RequestStatus.EN_TRAITEMENT,
    RequestStatus.EN_TRAITEMENT: RequestStatus.PRETE,
    RequestStatus.PRETE: RequestStatus.REMISE,
}


# Rejet (US-012) : depuis Reçue ou En traitement seulement (PRD §6 capacité 9,
# epic-003-refinement.md Q2). Rejetée est un statut final.
REJECTABLE = frozenset({RequestStatus.RECUE, RequestStatus.EN_TRAITEMENT})
MAX_REASON_LENGTH = 500


@dataclass(frozen=True)
class RequestDetail:
    view: RequestView
    history: list[StatusChange]
    next_status: RequestStatus | None
    attachments: list[Attachment]
    archived: bool = False


# Archivage (US-022, epic-005-refinement.md Q1) : calculé à la lecture, rien n'est stocké.
ARCHIVE_AFTER = timedelta(days=183)


def is_archived(status: RequestStatus, last_change: datetime | None, now: datetime) -> bool:
    """Archivée : à un statut final depuis plus de 6 mois (date de la dernière ligne d'historique)."""
    return status in FINAL_STATUSES and last_change is not None and now - last_change > ARCHIVE_AFTER


def split_archived(repo: RequestRepository, views: list[RequestView], archived: bool, now: datetime | None = None) -> list[RequestView]:
    """Les seules demandes archivées (`archived=True`) ou les seules demandes courantes."""
    at = (now or datetime.now(UTC)).astimezone(UTC)
    last = repo.last_changes()
    return [v for v in views if is_archived(v.request.status, last.get(v.request.id), at) is archived]


def erase_on_entering(status: RequestStatus) -> frozenset:
    """Les natures de fichiers à effacer quand une demande entre dans `status` (ADR-010) :
    carte et justificatifs à tout statut final ; jamais le document final."""
    return PERSONAL_ATTACHMENT_KINDS if status in FINAL_STATUSES else frozenset()


def next_status(current: RequestStatus) -> RequestStatus | None:
    """Le seul statut vers lequel l'agent peut faire passer la demande, ou None."""
    return NEXT_STATUS.get(current)


def parse_status_filter(value: str | None) -> RequestStatus | None:
    if value is None:
        return None
    try:
        return RequestStatus(value)
    except ValueError as error:
        raise InvalidStatusFilterError(value) from error


def can_reject(actor: User, current: RequestStatus) -> bool:
    """Seul l'agent rejette, et seulement une demande Reçue ou En traitement."""
    return actor.role is Role.AGENT and current in REJECTABLE


def next_status_for(actor: User, current: RequestStatus) -> RequestStatus | None:
    """Le prochain statut que CET utilisateur peut donner : seul l'agent fait avancer (PRD §5)."""
    return next_status(current) if actor.role is Role.AGENT else None


def list_requests(
    repo: RequestRepository,
    actor: User,
    status: str | None = None,
    filters: "bll_search.RequestFilters | None" = None,
    archived: bool = False,
) -> list[RequestView]:
    """La file : réservée au personnel administratif ; filtres et recherche (US-018) ;
    demandes courantes, ou archives seulement (US-022)."""
    require_role(actor, *STAFF)
    views = repo.list_views(parse_status_filter(status))
    views = bll_search.apply(views, filters) if filters else views
    return split_archived(repo, views, archived)


def list_my_requests(repo: RequestRepository, actor: User, archived: bool = False) -> list[RequestView]:
    require_role(actor, Role.ETUDIANT)
    return split_archived(repo, repo.list_views_for_student(actor.id), archived)


def expire_overdue(repo: RequestRepository, now: datetime | None = None) -> list[RequestView]:
    """Passe à Expirée toute demande Soumise dont l'échéance est passée (US-017, ADR-007).

    Seules les demandes Soumises expirent : une demande reçue, même en retard, ne bouge pas.
    Le changement est conditionnel ; une demande reçue au même instant n'expire donc pas.
    Carte et pièces sont effacées (ADR-010). Auteur : aucun (« Système »).
    Renvoie les demandes expirées, à leur nouveau statut, pour l'e-mail.
    """
    at = (now or datetime.now(UTC)).astimezone(UTC)
    expired = []
    for view in repo.list_views(RequestStatus.SOUMISE):
        if view.request.expected_expiry_at > at:
            continue
        if repo.change_status(
            view.request.id,
            RequestStatus.SOUMISE,
            RequestStatus.EXPIREE,
            author_id=None,
            at=at,
            erase_kinds=erase_on_entering(RequestStatus.EXPIREE),
        ):
            expired.append(repo.get_view(view.request.id))
    return expired


def get_request_detail(repo: RequestRepository, actor: User, request_id: int) -> RequestDetail:
    """Le personnel lit toute demande ; un étudiant, seulement la sienne (404 sinon)."""
    view = repo.get_view(request_id)
    if view is None:
        raise RequestNotFoundError(request_id)
    if actor.role is Role.ETUDIANT and view.request.student_id != actor.id:
        raise RequestNotFoundError(request_id)
    history = repo.history(request_id)
    last_change = history[-1].changed_at if history else None
    return RequestDetail(
        view=view,
        history=history,
        next_status=next_status_for(actor, view.request.status),
        attachments=repo.list_attachments(request_id),
        archived=is_archived(view.request.status, last_change, datetime.now(UTC)),
    )


def advance_request(
    repo: RequestRepository, actor: User, request_id: int, target: str, now: datetime | None = None
) -> RequestDetail:
    """L'agent connecté fait passer la demande à `target`, qui doit être son prochain statut."""
    require_role(actor, Role.AGENT)
    target_status = parse_status_filter(target)
    view = repo.get_view(request_id)
    if view is None:
        raise RequestNotFoundError(request_id)
    current = view.request.status
    allowed = next_status(current)
    if allowed is None:
        raise TransitionNotAllowedError("Cette demande est terminée : son statut ne peut plus changer.")
    if target_status != allowed:
        raise TransitionNotAllowedError(
            "Une demande ne peut avancer que d'une étape à la fois, dans l'ordre : "
            "Soumise, Reçue, En traitement, Prête, Remise."
        )
    at = (now or datetime.now(UTC)).astimezone(UTC)
    if not repo.change_status(
        request_id, current, allowed, author_id=actor.id, at=at, erase_kinds=erase_on_entering(allowed)
    ):
        raise TransitionNotAllowedError("Cette demande vient d'être modifiée par quelqu'un d'autre. Rechargez la page.")
    return get_request_detail(repo, actor, request_id)


def clean_reason(reason: str | None) -> str:
    cleaned = " ".join((reason or "").split())
    if not cleaned:
        raise RejectionReasonRequiredError()
    if len(cleaned) > MAX_REASON_LENGTH:
        raise RejectionReasonTooLongError()
    return cleaned


def reject_request(
    repo: RequestRepository, actor: User, request_id: int, reason: str | None, now: datetime | None = None
) -> RequestDetail:
    """L'agent rejette la demande avec un motif obligatoire, visible par l'étudiant (PRD §2)."""
    require_role(actor, Role.AGENT)
    cleaned = clean_reason(reason)
    view = repo.get_view(request_id)
    if view is None:
        raise RequestNotFoundError(request_id)
    current = view.request.status
    if current not in REJECTABLE:
        raise TransitionNotAllowedError("Seule une demande Reçue ou En traitement peut être rejetée.")
    at = (now or datetime.now(UTC)).astimezone(UTC)
    if not repo.change_status(
        request_id,
        current,
        RequestStatus.REJETEE,
        author_id=actor.id,
        at=at,
        rejection_reason=cleaned,
        erase_kinds=erase_on_entering(RequestStatus.REJETEE),
    ):
        raise TransitionNotAllowedError("Cette demande vient d'être modifiée par quelqu'un d'autre. Rechargez la page.")
    return get_request_detail(repo, actor, request_id)
