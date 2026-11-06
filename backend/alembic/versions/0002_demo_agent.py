"""Squelette (US-005) : agent émulé, auteur des transitions. Supprimé à l'epic-002.

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-06
"""

from datetime import UTC, datetime

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

DEMO_AGENT_EMAIL = "agent.demo@fds-admin.invalid"


def upgrade() -> None:
    users = sa.table(
        "users",
        sa.column("first_name", sa.String),
        sa.column("last_name", sa.String),
        sa.column("email", sa.String),
        sa.column("student_number", sa.String),
        sa.column("password_hash", sa.String),
        sa.column("role", sa.String),
        sa.column("created_at", sa.DateTime(timezone=True)),
    )
    op.bulk_insert(
        users,
        [
            {
                "first_name": "Agent",
                "last_name": "Démo",
                "email": DEMO_AGENT_EMAIL,
                "student_number": None,
                "password_hash": None,
                "role": "agent",
                "created_at": datetime(2026, 11, 6, tzinfo=UTC),
            }
        ],
    )


def downgrade() -> None:
    op.execute(sa.text("DELETE FROM users WHERE email = :email").bindparams(email=DEMO_AGENT_EMAIL))
