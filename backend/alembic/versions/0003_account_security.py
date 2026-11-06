"""Comptes (US-006) : champs de sécurité de `users` pour l'epic-002.

Nombre d'échecs de connexion et fin de blocage (US-007), jeton de
réinitialisation haché et son expiration (US-010).

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-06
"""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch:
        batch.add_column(sa.Column("failed_login_count", sa.Integer, nullable=False, server_default="0"))
        batch.add_column(sa.Column("locked_until", sa.DateTime(timezone=True)))
        batch.add_column(sa.Column("reset_token_hash", sa.String(128)))
        batch.add_column(sa.Column("reset_token_expires_at", sa.DateTime(timezone=True)))


def downgrade() -> None:
    with op.batch_alter_table("users") as batch:
        batch.drop_column("reset_token_expires_at")
        batch.drop_column("reset_token_hash")
        batch.drop_column("locked_until")
        batch.drop_column("failed_login_count")
