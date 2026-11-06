"""Squelette (US-004) : utilisateurs, types de documents, demandes, historique.

Insère l'étudiant émulé du squelette (matricule 999, supprimé à l'epic-002)
et les trois types de documents de départ (PRD §6).

Revision ID: 0001
Revises:
Create Date: 2026-11-06
"""

from datetime import UTC, datetime

import sqlalchemy as sa
from alembic import op

from app.dal.dal_tables import ROLE_CHECK, STATUS_CHECK, STUDY_YEAR_CHECK

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    users = op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("last_name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("student_number", sa.String(50), unique=True),
        sa.Column("password_hash", sa.String(255)),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(ROLE_CHECK, name="ck_users_role"),
    )
    document_types = op.create_table(
        "document_types",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("label", sa.String(100), nullable=False, unique=True),
        sa.Column("delay_days", sa.Integer, nullable=False),
        sa.Column("requires_study_year", sa.Boolean, nullable=False),
        sa.Column("active", sa.Boolean, nullable=False),
    )
    op.create_table(
        "requests",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("ticket", sa.String(30), nullable=False, unique=True),
        sa.Column("student_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False, index=True),
        sa.Column("document_type_id", sa.Integer, sa.ForeignKey("document_types.id"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, index=True),
        sa.Column("study_year", sa.String(10)),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expected_expiry_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(STATUS_CHECK, name="ck_requests_status"),
        sa.CheckConstraint(STUDY_YEAR_CHECK, name="ck_requests_study_year"),
    )
    op.create_table(
        "status_history",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("request_id", sa.Integer, sa.ForeignKey("requests.id"), nullable=False, index=True),
        sa.Column("old_status", sa.String(20)),
        sa.Column("new_status", sa.String(20), nullable=False),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("author_id", sa.Integer, sa.ForeignKey("users.id")),
    )

    op.bulk_insert(
        users,
        [
            {
                "first_name": "Étudiant",
                "last_name": "Démo",
                "email": "etudiant.demo@fds-admin.invalid",
                "student_number": "999",
                "password_hash": None,
                "role": "etudiant",
                "created_at": datetime(2026, 11, 6, tzinfo=UTC),
            }
        ],
    )
    op.bulk_insert(
        document_types,
        [
            {"label": "Relevé de notes", "delay_days": 8, "requires_study_year": True, "active": True},
            {"label": "Attestation", "delay_days": 8, "requires_study_year": False, "active": True},
            {"label": "Certificat MPC-II", "delay_days": 8, "requires_study_year": False, "active": True},
        ],
    )


def downgrade() -> None:
    op.drop_table("status_history")
    op.drop_table("requests")
    op.drop_table("document_types")
    op.drop_table("users")
