"""Évaluation de satisfaction après la Remise (US-024, PRD capacité 20 ; refinement Q3).

Note de 1 à 5 et commentaire facultatif, une seule fois, par l'étudiant de la demande,
seulement sur une demande Remise et non archivée. Elle mesure l'indicateur du PRD §11.
"""

from datetime import UTC, datetime

from app.bll import bll_lifecycle
from app.bll.bll_access import require_role
from app.core.exceptions import (
    DuplicateKeyError,
    InvalidScoreError,
    RatingCommentTooLongError,
    RatingNotAllowedError,
)
from app.dal.dal_ratings import RatingRepository
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import MAX_RATING_COMMENT, RATING_MAX, RATING_MIN, SATISFIED_FROM, RequestStatus, Role
from app.entities.ent_request import Rating, User


def is_satisfied(rating: Rating) -> bool:
    return rating.score >= SATISFIED_FROM


def check_score(score: int) -> int:
    if isinstance(score, bool) or not isinstance(score, int) or not RATING_MIN <= score <= RATING_MAX:
        raise InvalidScoreError()
    return score


def clean_comment(comment: str | None) -> str | None:
    cleaned = (comment or "").strip()
    if len(cleaned) > MAX_RATING_COMMENT:
        raise RatingCommentTooLongError()
    return cleaned or None


def can_rate(actor: User, status: RequestStatus, archived: bool, existing: Rating | None) -> bool:
    return actor.role is Role.ETUDIANT and status is RequestStatus.REMISE and not archived and existing is None


def get_rating(repo: RequestRepository, ratings: RatingRepository, actor: User, request_id: int) -> tuple[Rating | None, bool]:
    """L'évaluation de la demande (ou None) et si CET utilisateur peut encore noter ; droits de la demande."""
    detail = bll_lifecycle.get_request_detail(repo, actor, request_id)
    existing = ratings.get(request_id)
    return existing, can_rate(actor, detail.view.request.status, detail.archived, existing)


def rate_request(
    repo: RequestRepository,
    ratings: RatingRepository,
    actor: User,
    request_id: int,
    score: int,
    comment: str | None = None,
    now: datetime | None = None,
) -> Rating:
    require_role(actor, Role.ETUDIANT)
    detail = bll_lifecycle.get_request_detail(repo, actor, request_id)
    if detail.view.request.status is not RequestStatus.REMISE:
        raise RatingNotAllowedError("Vous pourrez noter le service une fois le document remis.")
    if detail.archived:
        raise RatingNotAllowedError("Cette demande est archivée : elle ne peut plus être évaluée.")
    if ratings.get(request_id) is not None:
        raise RatingNotAllowedError("Vous avez déjà évalué cette demande.")
    try:
        return ratings.add(request_id, check_score(score), clean_comment(comment), (now or datetime.now(UTC)).astimezone(UTC))
    except DuplicateKeyError as error:
        raise RatingNotAllowedError("Vous avez déjà évalué cette demande.") from error
