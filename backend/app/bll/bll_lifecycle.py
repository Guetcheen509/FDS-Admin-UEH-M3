"""Cycle de vie d'une demande (WS-03) : la machine à états et les lectures du suivi.

Squelette (US-005) : seule la chaîne en avant existe. Le rejet, l'annulation et
l'expiration s'ajouteront à NEXT_STATUS (epic-003, epic-004).
"""

from dataclasses import dataclass
from datetime import UTC, datetime

from app.core.exceptions import (
    DemoAgentMissingError,
    DemoStudentMissingError,
    InvalidStatusFilterError,
    RequestNotFoundError,
    TransitionNotAllowedError,
)
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus
from app.entities.ent_request import RequestView, StatusChange

NEXT_STATUS: dict[RequestStatus, RequestStatus] = {
    RequestStatus.SOUMISE: RequestStatus.RECUE,
    RequestStatus.RECUE: RequestStatus.EN_TRAITEMENT,
    RequestStatus.EN_TRAITEMENT: RequestStatus.PRETE,
    RequestStatus.PRETE: RequestStatus.REMISE,
}


@dataclass(frozen=True)
class RequestDetail:
    view: RequestView
    history: list[StatusChange]
    next_status: RequestStatus | None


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


def list_requests(repo: RequestRepository, status: str | None = None) -> list[RequestView]:
    return repo.list_views(parse_status_filter(status))


def list_my_requests(repo: RequestRepository) -> list[RequestView]:
    """Demandes de l'étudiant émulé ; l'epic-002 passera l'étudiant connecté."""
    student = repo.get_demo_student()
    if student is None:
        raise DemoStudentMissingError()
    return repo.list_views_for_student(student.id)


def get_request_detail(repo: RequestRepository, request_id: int) -> RequestDetail:
    view = repo.get_view(request_id)
    if view is None:
        raise RequestNotFoundError(request_id)
    return RequestDetail(
        view=view,
        history=repo.history(request_id),
        next_status=next_status(view.request.status),
    )


def advance_request(
    repo: RequestRepository, request_id: int, target: str, now: datetime | None = None
) -> RequestDetail:
    """Fait passer la demande à `target`, qui doit être son prochain statut."""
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
    agent = repo.get_demo_agent()
    if agent is None:
        raise DemoAgentMissingError()
    at = (now or datetime.now(UTC)).astimezone(UTC)
    if not repo.change_status(request_id, current, allowed, author_id=agent.id, at=at):
        raise TransitionNotAllowedError("Cette demande vient d'être modifiée par quelqu'un d'autre. Rechargez la page.")
    return get_request_detail(repo, request_id)
