"""Messages entre l'étudiant et l'agent sur une demande (US-023, PRD capacité 19).

Règles (epic-005-refinement.md Q2) : l'étudiant propriétaire et l'agent écrivent, le
responsable lit ; 1 000 caractères au plus ; jamais sur une demande archivée. Lire et
écrire suivent les droits de la demande (404 pour la demande d'un autre étudiant).
"""

from datetime import UTC, datetime

from app.bll import bll_lifecycle
from app.bll.bll_access import require_role
from app.core.exceptions import ArchivedRequestError, EmptyMessageError, MessageTooLongError
from app.dal.dal_messages import MessageRepository
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import MAX_MESSAGE_LENGTH, Role
from app.entities.ent_request import Message, RequestView, User

WRITERS = (Role.ETUDIANT, Role.AGENT)


def clean_body(body: str | None) -> str:
    cleaned = (body or "").strip()
    if not cleaned:
        raise EmptyMessageError()
    if len(cleaned) > MAX_MESSAGE_LENGTH:
        raise MessageTooLongError()
    return cleaned


def can_write(actor: User, archived: bool) -> bool:
    return actor.role in WRITERS and not archived


def list_messages(repo: RequestRepository, messages: MessageRepository, actor: User, request_id: int) -> list[Message]:
    bll_lifecycle.get_request_detail(repo, actor, request_id)
    return messages.list_for_request(request_id)


def post_message(
    repo: RequestRepository,
    messages: MessageRepository,
    actor: User,
    request_id: int,
    body: str | None,
    now: datetime | None = None,
) -> RequestView | None:
    """Enregistre le message. Renvoie la demande si l'étudiant doit être prévenu
    (l'agent a écrit), sinon None."""
    require_role(actor, *WRITERS)
    detail = bll_lifecycle.get_request_detail(repo, actor, request_id)
    if detail.archived:
        raise ArchivedRequestError()
    messages.add(request_id, actor.id, clean_body(body), (now or datetime.now(UTC)).astimezone(UTC))
    return detail.view if actor.role is Role.AGENT else None
