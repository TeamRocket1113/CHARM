"""add preferred_cuisines to health_profiles

Revision ID: 0002
Revises: 0001
Create Date: 2026-07-20
"""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "health_profiles",
        sa.Column("preferred_cuisines", sa.JSON, nullable=False, server_default="[]"),
    )


def downgrade() -> None:
    op.drop_column("health_profiles", "preferred_cuisines")
