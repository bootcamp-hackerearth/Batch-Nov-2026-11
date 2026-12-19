"""Baseline schema

Revision ID: 1956912dea46
Revises:
Create Date: 2026-12-19 15:29:10.221227

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '1956912dea46'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Sprint 2 core tables are managed safely without dropping raw/Sprint 1 tables
    # (customer, orders, product_category, email_event, loyalty_account, app_activity_month).
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())

    if 'snapshot_feature' not in existing_tables:
        op.create_table(
            'snapshot_feature',
            sa.Column('customer_id', sa.String(length=32), nullable=False),
            sa.Column('snapshot_date', sa.Date(), nullable=False),
            sa.Column('recency_days', sa.Integer(), nullable=True),
            sa.Column('frequency_365d', sa.Integer(), nullable=False, server_default='0'),
            sa.Column('monetary_365d', sa.Numeric(precision=12, scale=2), nullable=False, server_default='0'),
            sa.Column('avg_basket_365d', sa.Numeric(precision=12, scale=2), nullable=False, server_default='0'),
            sa.Column('share_discount_orders_90d', sa.Numeric(precision=5, scale=4), nullable=False, server_default='0'),
            sa.Column('email_open_rate_90d', sa.Numeric(precision=5, scale=4), nullable=False, server_default='0'),
            sa.Column('app_sessions_30d', sa.Integer(), nullable=False, server_default='0'),
            sa.Column('loyalty_points_balance', sa.Integer(), nullable=True),
            sa.Column('label_churn', sa.Integer(), nullable=False, server_default='0'),
            sa.CheckConstraint('label_churn IN (0, 1)', name='ck_snapshot_label_churn'),
            sa.PrimaryKeyConstraint('customer_id', 'snapshot_date'),
        )

    if 'score' not in existing_tables:
        op.create_table(
            'score',
            sa.Column('customer_id', sa.String(length=32), nullable=False),
            sa.Column('score_date', sa.Date(), nullable=False),
            sa.Column('churn_probability', sa.Numeric(precision=5, scale=4), nullable=False),
            sa.Column('reason_1', sa.String(length=255), nullable=True),
            sa.Column('reason_2', sa.String(length=255), nullable=True),
            sa.Column('reason_3', sa.String(length=255), nullable=True),
            sa.Column('model_version', sa.String(length=64), nullable=False),
            sa.CheckConstraint(
                'churn_probability >= 0 AND churn_probability <= 1',
                name='ck_score_prob_range',
            ),
            sa.PrimaryKeyConstraint('customer_id', 'score_date'),
        )

    if 'journey_assignment' not in existing_tables:
        op.create_table(
            'journey_assignment',
            sa.Column('campaign_id', sa.String(length=32), nullable=False),
            sa.Column('customer_id', sa.String(length=32), nullable=False),
            sa.Column('group', sa.String(length=16), nullable=False),
            sa.Column('offer_code', sa.String(length=64), nullable=True),
            sa.Column(
                'entered_at',
                sa.DateTime(),
                nullable=False,
                server_default=sa.text('CURRENT_TIMESTAMP'),
            ),
            sa.Column('retained_90d', sa.Integer(), nullable=True),
            sa.PrimaryKeyConstraint('campaign_id', 'customer_id'),
        )

    if 'model_registry' not in existing_tables:
        op.create_table(
            'model_registry',
            sa.Column('model_version', sa.String(length=64), nullable=False),
            sa.Column('trained_at', sa.DateTime(), nullable=False),
            sa.Column('auc_test', sa.Numeric(precision=6, scale=4), nullable=False),
            sa.Column('precision_top_decile', sa.Numeric(precision=6, scale=4), nullable=False),
            sa.Column('features', sa.JSON(), nullable=False),
            sa.Column('file_path', sa.String(length=512), nullable=False),
            sa.PrimaryKeyConstraint('model_version'),
        )


def downgrade():
    # Intentionally no-op to prevent accidental loss of existing churn/campaign data.
    pass