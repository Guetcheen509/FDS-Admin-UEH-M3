"""Contrôle d'accès (US-009) : suppression des utilisateurs émulés du squelette.

Décidé par l'équipe le 2026-11-06 (`epic-002-refinement.md` Q3) : l'étudiant
émulé (matricule 999), l'agent émulé, leurs demandes et l'historique de ces
demandes disparaissent. Ce ne sont que des données de test du squelette
(US-004, US-005) : aucune demande réelle n'a pu être créée à leur nom, puisque
toute soumission passait par l'étudiant émulé. Rien d'autre n'est touché.

La descente remet les deux utilisateurs émulés, pas les données de test.

Revision ID: 0004
Revises: 0003
Create Date: 2026-11-06
"""

from datetime import UTC, datetime

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

DEMO_EMAILS = ("etudiant.demo@fds-admin.invalid", "agent.demo@fds-admin.invalid")


def upgrade() -> None:
    demo_ids = "SELECT id FROM users WHERE email IN (:student, :agent)"
    params = {"student": DEMO_EMAILS[0], "agent": DEMO_EMAILS[1]}
    demo_requests = f"SELECT id FROM requests WHERE student_id IN ({demo_ids})"
    op.execute(sa.text(f"DELETE FROM status_history WHERE request_id IN ({demo_requests})").bindparams(**params))
    op.execute(sa.text(f"DELETE FROM requests WHERE student_id IN ({demo_ids})").bindparams(**params))
    # Une transition faite par l'agent émulé sur une autre demande n'a pas pu exister
    # (toutes les demandes appartenaient à l'étudiant émulé) ; par sûreté, on détache l'auteur.
    op.execute(sa.text(f"UPDATE status_history SET author_id = NULL WHERE author_id IN ({demo_ids})").bindparams(**params))
    op.execute(sa.text("DELETE FROM users WHERE email IN (:student, :agent)").bindparams(**params))


def downgrade() -> None:
    users = sa.table(
        "users",
        sa.column("first_name", sa.String),
        sa.column("last_name", sa.String),
        sa.column("email", sa.String),
        sa.column("student_number", sa.String),
        sa.column("password_hash", sa.String),
        sa.column("role", sa.String),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("failed_login_count", sa.Integer),
    )
    created = datetime(2026, 11, 6, tzinfo=UTC)
    op.bulk_insert(
        users,
        [
            {"first_name": "Étudiant", "last_name": "Démo", "email": DEMO_EMAILS[0], "student_number": "999",
             "password_hash": None, "role": "etudiant", "created_at": created, "failed_login_count": 0},
            {"first_name": "Agent", "last_name": "Démo", "email": DEMO_EMAILS[1], "student_number": None,
             "password_hash": None, "role": "agent", "created_at": created, "failed_login_count": 0},
        ],
    )
