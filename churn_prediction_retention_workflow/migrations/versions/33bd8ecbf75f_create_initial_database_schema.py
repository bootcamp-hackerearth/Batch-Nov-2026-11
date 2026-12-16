
"""Create initial database schema

Revision ID: 33bd8ecbf75f
Revises:
Create Date: 2026-12-16

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "33bd8ecbf75f"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # 1. Snapshot feature table
    op.create_table(
        "snapshot_feature",
        sa.Column("customer_id", sa.String(100), nullable=False),
        sa.Column("snapshot_date", sa.Date(), nullable=False),
        sa.Column("recency_days", sa.Integer(), nullable=False),
        sa.Column("frequency_365d", sa.Integer(), nullable=False),
        sa.Column("monetary_365d", sa.Numeric(12, 2), nullable=False),
        sa.Column("avg_basket_365d", sa.Numeric(12, 2), nullable=False),
        sa.Column("share_discount_orders_90d", sa.Numeric(5, 4), nullable=False),
        sa.Column("email_open_rate_90d", sa.Numeric(5, 4), nullable=False),
        sa.Column("app_sessions_30d", sa.Integer(), nullable=False),
        sa.Column("loyalty_points_balance", sa.Integer(), nullable=False),
        sa.Column("label_churn", sa.Boolean(), nullable=True),
        sa.PrimaryKeyConstraint("customer_id", "snapshot_date"),
    )

    # 2. Score table
    op.create_table(
        "score",
        sa.Column("customer_id", sa.String(100), nullable=False),
        sa.Column("score_date", sa.Date(), nullable=False),
        sa.Column("churn_probability", sa.Numeric(5, 4), nullable=False),
        sa.Column("reason_1", sa.String(255), nullable=True),
        sa.Column("reason_2", sa.String(255), nullable=True),
        sa.Column("reason_3", sa.String(255), nullable=True),
        sa.Column("model_version", sa.String(100), nullable=False),
        sa.PrimaryKeyConstraint("customer_id", "score_date"),
    )

    # 3. Journey assignment table
    op.create_table(
        "journey_assignment",
        sa.Column("campaign_id", sa.String(100), nullable=False),
        sa.Column("customer_id", sa.String(100), nullable=False),
        sa.Column("group", sa.String(20), nullable=False),
        sa.Column("offer_code", sa.String(100), nullable=True),
        sa.Column("entered_at", sa.Date(), nullable=False),
        sa.Column("retained_90d", sa.Boolean(), nullable=True),
        sa.CheckConstraint(
            "`group` IN ('treatment', 'control')",
            name="ck_journey_assignment_group",
        ),
        sa.PrimaryKeyConstraint("campaign_id", "customer_id"),
    )

    # 4. Model registry table
    op.create_table(
        "model_registry",
        sa.Column("model_version", sa.String(100), nullable=False),
        sa.Column("trained_at", sa.DateTime(), nullable=False),
        sa.Column("auc_test", sa.Numeric(5, 4), nullable=False),
        sa.Column("precision_top_decile", sa.Numeric(5, 4), nullable=False),
        sa.Column("features", sa.JSON(), nullable=False),
        sa.Column("file_path", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("model_version"),
    )


def downgrade():
    # Drop tables in reverse creation order.
    op.drop_table("model_registry")
    op.drop_table("journey_assignment")
    op.drop_table("score")
    op.drop_table("snapshot_feature")
