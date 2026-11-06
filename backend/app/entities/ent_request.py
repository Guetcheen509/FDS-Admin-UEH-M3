"""Objets du domaine des demandes : de simples données, sans stockage ni HTTP."""

from dataclasses import dataclass
from datetime import datetime

from app.entities.ent_reference import RequestStatus, Role


@dataclass(frozen=True)
class User:
    id: int
    first_name: str
    last_name: str
    role: Role


@dataclass(frozen=True)
class DocumentType:
    id: int
    label: str
    delay_days: int
    requires_study_year: bool
    active: bool


@dataclass(frozen=True)
class Request:
    id: int
    ticket: str
    student_id: int
    document_type_id: int
    status: RequestStatus
    study_year: str | None
    submitted_at: datetime
    expected_expiry_at: datetime


@dataclass(frozen=True)
class NewRequest:
    """Ce que la BLL demande à la DAL d'enregistrer."""

    ticket: str
    student_id: int
    document_type_id: int
    status: RequestStatus
    study_year: str | None
    submitted_at: datetime
    expected_expiry_at: datetime
