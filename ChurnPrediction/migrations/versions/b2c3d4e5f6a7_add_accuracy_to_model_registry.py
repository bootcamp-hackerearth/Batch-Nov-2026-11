"""Add test accuracy to model registry

Revision ID: b2c3d4e5f6a7
Revises: a01159adbc49
Create Date: 2026-12-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b2c3d4e5f6a7"
down_revision: Union[str, Sequence[str], None] = "a01159adbc49"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "model_registry",
        sa.Column("accuracy_test", sa.Numeric(5, 4), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("model_registry", "accuracy_test")
