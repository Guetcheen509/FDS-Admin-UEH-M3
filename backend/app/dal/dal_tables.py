"""Tables SQLAlchemy. La forme sur le disque ne quitte jamais la DAL :
les dépôts convertissent chaque ligne en entity avant de la rendre."""

from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, LargeBinary, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.dal.database import Base
from app.entities.ent_reference import STUDY_YEARS, AttachmentKind, RequestStatus, Role


def _in_list(column: str, values) -> str:
    quoted = ", ".join(f"'{v}'" for v in values)
    return f"{column} IN ({quoted})"


STATUS_CHECK = _in_list("status", [s.value for s in RequestStatus])
ROLE_CHECK = _in_list("role", [r.value for r in Role])
STUDY_YEAR_CHECK = "study_year IS NULL OR " + _in_list("study_year", STUDY_YEARS)
KIND_CHECK = _in_list("kind", [k.value for k in AttachmentKind])


class UserRow(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint(ROLE_CHECK, name="ck_users_role"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    student_number: Mapped[str | None] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Sécurité des comptes (migration 0003, epic-002).
    failed_login_count: Mapped[int] = mapped_column(Integer, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reset_token_hash: Mapped[str | None] = mapped_column(String(128))
    reset_token_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class DocumentTypeRow(Base):
    __tablename__ = "document_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    label: Mapped[str] = mapped_column(String(100), unique=True)
    delay_days: Mapped[int] = mapped_column(Integer)
    requires_study_year: Mapped[bool] = mapped_column(Boolean)
    active: Mapped[bool] = mapped_column(Boolean)


class RequestRow(Base):
    __tablename__ = "requests"
    __table_args__ = (
        CheckConstraint(STATUS_CHECK, name="ck_requests_status"),
        CheckConstraint(STUDY_YEAR_CHECK, name="ck_requests_study_year"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticket: Mapped[str] = mapped_column(String(30), unique=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    document_type_id: Mapped[int] = mapped_column(ForeignKey("document_types.id"))
    status: Mapped[str] = mapped_column(String(20), index=True)
    study_year: Mapped[str | None] = mapped_column(String(10))
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expected_expiry_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Motif saisi par l'agent au rejet (US-012, PRD §2 : aucun rejet sans motif).
    rejection_reason: Mapped[str | None] = mapped_column(Text)


class StatusHistoryRow(Base):
    """Historique des statuts : ajout seul, jamais modifié ni effacé."""

    __tablename__ = "status_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id"), index=True)
    old_status: Mapped[str | None] = mapped_column(String(20))
    new_status: Mapped[str] = mapped_column(String(20))
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # NULL = le Système (expiration, remise au téléchargement).
    author_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class AttachmentRow(Base):
    """Carte, pièces et document final, stockés en base (ADR-014).

    `content` devient NULL quand le fichier est supprimé (ADR-010) : la ligne
    reste, avec `deleted_at`.
    """

    __tablename__ = "attachments"
    __table_args__ = (CheckConstraint(KIND_CHECK, name="ck_attachments_kind"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id"), index=True)
    kind: Mapped[str] = mapped_column(String(20))
    filename: Mapped[str] = mapped_column(String(200))
    content_type: Mapped[str] = mapped_column(String(50))
    size: Mapped[int] = mapped_column(Integer)
    content: Mapped[bytes | None] = mapped_column(LargeBinary)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class MessageRow(Base):
    """Message de l'étudiant ou de l'agent sur une demande (US-023)."""

    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id"), index=True)
    author_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class RatingRow(Base):
    """Évaluation de satisfaction d'une demande remise (US-024) : une seule par demande."""

    __tablename__ = "ratings"
    __table_args__ = (CheckConstraint("score BETWEEN 1 AND 5", name="ck_ratings_score"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id"), unique=True)
    score: Mapped[int] = mapped_column(Integer)
    comment: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
