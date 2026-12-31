from sqlalchemy import (
    Boolean,
    Date,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.connection import Base


class SnapshotFeatureModel(Base):
    __tablename__ = "snapshot_feature"

    customer_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    snapshot_date: Mapped[object] = mapped_column(
        Date, primary_key=True
    )

    recency_days: Mapped[int] = mapped_column(Integer)
    frequency_365d: Mapped[int] = mapped_column(Integer)

    monetary_365d: Mapped[float] = mapped_column(
        Numeric(12, 2)
    )

    avg_basket_365d: Mapped[float] = mapped_column(
        Numeric(12, 2)
    )

    days_between_last_two_purchases: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    share_discount_orders_90d: Mapped[float] = mapped_column(
        Numeric(5, 4)
    )

    categories_bought_365d: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0
    )

    email_open_rate_90d: Mapped[float] = mapped_column(
        Numeric(5, 4)
    )

    app_sessions_30d: Mapped[int] = mapped_column(Integer)
    loyalty_points_balance: Mapped[int] = mapped_column(Integer)

    label_churn: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True
    )