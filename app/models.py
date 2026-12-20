from sqlalchemy import (
    Boolean,
    Column,
    Date,
    Integer,
    JSON,
    Numeric,
    String,
    Table,
    Text,
    TIMESTAMP,
    desc,
    false,
    select
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


PROMOTION_LIFT = 1.10

class Base(DeclarativeBase):
    pass

class SnapshotFeature(Base):
    __tablename__ = "snapshot_feature"

    customer_id: Mapped[str] = mapped_column(
        String(255), primary_key=True
    )
    snapshot_date: Mapped[Date] = mapped_column(
        Date, primary_key=True
    )
    recency_days: Mapped[int | None] = mapped_column(Integer)
    frequency_365d: Mapped[int | None] = mapped_column(Integer)
    monetary_365d: Mapped[float | None] = mapped_column(Numeric(12, 2))
    avg_basket_365d: Mapped[float | None] = mapped_column(Numeric(12, 2))
    days_between_last_two_purchases: Mapped[int | None] = mapped_column(Integer)
    categories_bought_365d: Mapped[int | None] = mapped_column(Integer)
    share_discount_orders_90d: Mapped[float | None] = mapped_column(Numeric(5, 4))
    email_open_rate_90d: Mapped[float | None] = mapped_column(Numeric(5, 4))
    app_sessions_30d: Mapped[int | None] = mapped_column(Integer)
    loyalty_points_balance: Mapped[int | None] = mapped_column(Integer)
    label_churn: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

score = Table(
    "score",
    Base.metadata,
    Column("customer_id", String(255)),
    Column("score_date", Date),
    Column("churn_probability", Numeric(5, 4)),
    Column("reason_1", Text),
    Column("reason_2", Text),
    Column("reason_3", Text),
    Column("model_version", String(255))
)

journey_assignment = Table(
    "journey_assignment",
    Base.metadata,
    Column("campaign_id", String(255)),
    Column("customer_id", String(255)),
    Column("group", String(255)),
    Column("offer_code", String(255), nullable=True),
    Column("entered_at", Date),
    Column("retained_90d", Boolean, nullable=True)
)

model_registry = Table(
    "model_registry",
    Base.metadata,
    Column("model_version", String(255), primary_key=True),
    Column("trained_at", TIMESTAMP),
    Column("auc_test", Numeric(5, 4)),
    Column("accuracy_test", Numeric(5, 4), nullable=True),
    Column("precision_top_decile", Numeric(5, 4)),
    Column("baseline_precision_top_decile", Numeric(5, 4)),
    Column(
        "is_promoted",
        Boolean,
        nullable=False,
        server_default=false()
    ),
    Column("features", JSON),
    Column("file_path", Text)
)

campaign = Table(
    "campaign",
    Base.metadata,
    Column("campaign_id", String(255), primary_key=True),
    Column("min_probability", Numeric(5, 4)),
    Column("bands", JSON),
    Column("control_pct", Integer),
    Column("seed", Integer)
)


def latest_promoted_model_statement():
    """Return the newest registry row that satisfies the R-03 gate."""
    return (
        select(model_registry)
        .where(model_registry.c.is_promoted.is_(True))
        .order_by(desc(model_registry.c.trained_at))
        .limit(1)
    )
