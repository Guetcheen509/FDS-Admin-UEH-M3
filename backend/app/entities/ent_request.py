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
    email: str = ""
    student_number: str | None = None


@dataclass(frozen=True)
class NewStudent:
    """Ce que la BLL demande à la DAL de créer à l'inscription (mot de passe déjà haché)."""

    first_name: str
    last_name: str
    email: str
    student_number: str
    password_hash: str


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


@dataclass(frozen=True)
class RequestView:
    """Une demande telle qu'on la liste et l'affiche : avec l'étudiant et le type."""

    request: Request
    student_first_name: str
    student_last_name: str
    document_type_label: str


@dataclass(frozen=True)
class StatusChange:
    """Une ligne de l'historique. `author_role` vaut None pour le Système."""

    old_status: RequestStatus | None
    new_status: RequestStatus
    changed_at: datetime
    author_id: int | None
    author_role: Role | None


@dataclass(frozen=True)
class Credentials:
    """Un compte avec ce qu'il faut pour vérifier une connexion. Ne quitte jamais la BLL."""

    user: User
    password_hash: str | None
    failed_login_count: int
    locked_until: datetime | None


@dataclass(frozen=True)
class NewUser:
    """Un compte du personnel à créer (US-008), mot de passe déjà haché."""

    first_name: str
    last_name: str
    email: str
    role: Role
    password_hash: str


@dataclass(frozen=True)
class OutgoingEmail:
    """Un e-mail à envoyer. Son contenu ne doit jamais être journalisé."""

    to: str
    subject: str
    body: str
