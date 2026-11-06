"""Règles métier des demandes (PRD §6, GLOSSARY.md). Aucune route, aucun SQL."""

import unicodedata
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from app.core.exceptions import (
    DocumentTypeNotFoundError,
    DuplicateKeyError,
    InvalidStudyYearError,
    StudyYearNotAllowedError,
    StudyYearRequiredError,
)
from app.bll import bll_attachments
from app.bll.bll_access import require_role
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import STUDY_YEARS, RequestStatus, Role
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
