"""Filtres et recherche de la file (US-018, PRD capacité 14 ; epic-004-refinement.md Q6).

Les critères sont appliqués par le serveur. Le filtrage se fait ici, en Python, sur les
demandes déjà lues : il compare sans casse ni accents et en heure d'Haïti, ce que SQLite
(tests) et PostgreSQL ne font pas de la même façon. Le volume du service le permet.
"""

import unicodedata
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.core.exceptions import DateRangeError, DocumentTypeNotFoundError, InvalidDateFilterError
from app.dal.dal_requests import RequestRepository
from app.entities.ent_request import RequestView

HAITI = ZoneInfo("America/Port-au-Prince")


@dataclass(frozen=True)
class RequestFilters:
    document_type_id: int | None = None
    text: str | None = None
    start: datetime | None = None  # inclus
    end: datetime | None = None  # exclu (lendemain de la date de fin, à minuit)


def fold(value: str) -> str:
    """Minuscules, sans accents : « Élodie » et « elodie » se valent."""
    return "".join(c for c in unicodedata.normalize("NFKD", value.casefold()) if not unicodedata.combining(c))


def parse_day(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise InvalidDateFilterError() from error


def build_filters(
    repo: RequestRepository,
    document_type_id: int | None = None,
    text: str | None = None,
    start_day: str | None = None,
    end_day: str | None = None,
) -> RequestFilters:
    if document_type_id is not None and repo.get_document_type(document_type_id) is None:
        raise DocumentTypeNotFoundError()
    first, last = parse_day(start_day), parse_day(end_day)
    if first and last and first > last:
        raise DateRangeError()
    cleaned = " ".join((text or "").split())
    return RequestFilters(
        document_type_id=document_type_id,
        text=fold(cleaned) if cleaned else None,
        start=datetime.combine(first, time.min, HAITI) if first else None,
        end=datetime.combine(last + timedelta(days=1), time.min, HAITI) if last else None,
    )


def matches(view: RequestView, filters: RequestFilters) -> bool:
    request = view.request
    if filters.document_type_id is not None and request.document_type_id != filters.document_type_id:
        return False
    if filters.start and request.submitted_at < filters.start:
        return False
    if filters.end and request.submitted_at >= filters.end:
        return False
    if filters.text:
        haystack = fold(f"{request.ticket} {view.student_first_name} {view.student_last_name}")
        return filters.text in haystack
    return True


def apply(views: list[RequestView], filters: RequestFilters) -> list[RequestView]:
    return [v for v in views if matches(v, filters)]
