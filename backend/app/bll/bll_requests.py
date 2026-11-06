"""Règles métier des demandes (PRD §6, GLOSSARY.md). Aucune route, aucun SQL."""

import unicodedata
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from app.core.exceptions import (
    RequestLockedError,
    RequestNotFoundError,
    TooManyFilesError,
    DocumentTypeNotFoundError,
    DuplicateKeyError,
    InvalidStudyYearError,
    StudyYearNotAllowedError,
    StudyYearRequiredError,
)
from app.bll import bll_attachments
from app.bll.bll_access import require_role
from app.bll.bll_lifecycle import erase_on_entering
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import MAX_ATTACHMENTS_PER_REQUEST, STUDY_YEARS, AttachmentKind, RequestStatus, Role
from app.entities.ent_request import DocumentType, NewRequest, Request, Upload, User

# La date du ticket est celle vécue par l'étudiant, en Haïti.
HAITI = ZoneInfo("America/Port-au-Prince")
TICKET_ATTEMPTS = 3


def ticket_prefix(first_name: str) -> str:
    """Deux premières lettres du prénom, en majuscules, sans accent (« Étudiant » → « ET »)."""
    ascii_name = unicodedata.normalize("NFKD", first_name).encode("ascii", "ignore").decode()
    letters = [c for c in ascii_name.upper() if "A" <= c <= "Z"]
    return "".join(letters[:2]).ljust(2, "X")


def ticket_day(submitted_at: datetime) -> str:
    """Jour du ticket (`AAAAMMJJ`), à l'heure d'Haïti."""
    return submitted_at.astimezone(HAITI).strftime("%Y%m%d")


def format_ticket(first_name: str, day: str, sequence: int) -> str:
    return f"FDS-{ticket_prefix(first_name)}-{day}-{sequence:03d}"


def check_study_year(document_type: DocumentType, study_year: str | None) -> None:
    if not document_type.requires_study_year:
        if study_year is not None:
            raise StudyYearNotAllowedError(document_type.label)
        return
    if study_year is None:
        raise StudyYearRequiredError(document_type.label)
    if study_year not in STUDY_YEARS:
        raise InvalidStudyYearError(study_year)


def list_document_types(repo: RequestRepository) -> list[DocumentType]:
    return repo.list_active_document_types()


def list_study_years() -> list[str]:
    return list(STUDY_YEARS)


def submit_request(
    repo: RequestRepository,
    student: User,
    document_type_id: int,
    study_year: str | None,
    now: datetime | None = None,
    card: Upload | None = None,
    attachments: list[Upload] | None = None,
) -> Request:
    """Soumet une demande au nom de l'étudiant connecté — et de lui seul (PRD §5),
    avec sa carte d'étudiant (obligatoire) et ses pièces (US-011)."""
    require_role(student, Role.ETUDIANT)
    files = bll_attachments.check_uploads(card, attachments or [])

    document_type = repo.get_document_type(document_type_id)
    if document_type is None or not document_type.active:
        raise DocumentTypeNotFoundError(document_type_id)
    check_study_year(document_type, study_year)

    submitted_at = (now or datetime.now(UTC)).astimezone(UTC)
    day = ticket_day(submitted_at)
    for _ in range(TICKET_ATTEMPTS):
        new = NewRequest(
            ticket=format_ticket(student.first_name, day, repo.count_tickets_of_day(day) + 1),
            student_id=student.id,
            document_type_id=document_type.id,
            status=RequestStatus.SOUMISE,
            study_year=study_year,
            submitted_at=submitted_at,
            expected_expiry_at=submitted_at + timedelta(days=document_type.delay_days),
        )
        try:
            return repo.add(new, author_id=student.id, attachments=files)
        except DuplicateKeyError:
            continue  # une autre demande a pris ce numéro au même instant
    raise DuplicateKeyError(f"ticket du {day}")


# --- Modifier et annuler (US-013, PRD §6 capacités 4 et 5) ---


def _own_submitted(repo: RequestRepository, student: User, request_id: int):
    """La demande de CET étudiant (404 sinon), encore Soumise (409 sinon)."""
    require_role(student, Role.ETUDIANT)
    view = repo.get_view(request_id)
    if view is None or view.request.student_id != student.id:
        raise RequestNotFoundError(request_id)
    if view.request.status is not RequestStatus.SOUMISE:
        raise RequestLockedError()
    return view


def can_edit(actor: User, student_id: int, status: RequestStatus) -> bool:
    return actor.role is Role.ETUDIANT and actor.id == student_id and status is RequestStatus.SOUMISE


def modify_request(
    repo: RequestRepository,
    student: User,
    request_id: int,
    document_type_id: int,
    study_year: str | None,
    card: Upload | None = None,
    attachments: list[Upload] | None = None,
    now: datetime | None = None,
) -> None:
    """Type, année, et éventuellement nouvelle carte ou nouvelles pièces ; le ticket ne change pas.

    Une nouvelle carte remplace l'ancienne ; de nouvelles pièces remplacent toutes les anciennes.
    """
    view = _own_submitted(repo, student, request_id)
    document_type = repo.get_document_type(document_type_id)
    if document_type is None or not document_type.active:
        raise DocumentTypeNotFoundError(document_type_id)
    check_study_year(document_type, study_year)

    new_files = []
    replace: set[AttachmentKind] = set()
    if card is not None:
        new_files.append(bll_attachments.check_upload(card, AttachmentKind.CARTE))
        replace.add(AttachmentKind.CARTE)
    if attachments:
        if 1 + len(attachments) > MAX_ATTACHMENTS_PER_REQUEST:
            raise TooManyFilesError()
        new_files += [bll_attachments.check_upload(a, AttachmentKind.JUSTIFICATIF) for a in attachments]
        replace.add(AttachmentKind.JUSTIFICATIF)

    at = (now or datetime.now(UTC)).astimezone(UTC)
    expiry = view.request.submitted_at + timedelta(days=document_type.delay_days)
    if not repo.update_submitted(
        request_id, document_type.id, study_year, expiry, new_files, replace, author_id=student.id, at=at
    ):
        raise RequestLockedError()


def cancel_request(repo: RequestRepository, student: User, request_id: int, now: datetime | None = None) -> None:
    """L'étudiant annule sa demande tant qu'elle est Soumise : statut final Annulée."""
    view = _own_submitted(repo, student, request_id)
    at = (now or datetime.now(UTC)).astimezone(UTC)
    if not repo.change_status(
        request_id,
        view.request.status,
        RequestStatus.ANNULEE,
        author_id=student.id,
        at=at,
        erase_kinds=erase_on_entering(RequestStatus.ANNULEE),
    ):
        raise RequestLockedError()
