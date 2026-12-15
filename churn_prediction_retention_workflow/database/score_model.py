
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from database.connection import Base


class ScoreModel(Base):
    __tablename__ = "score"

    customer_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    score_date: Mapped[date] = mapped_column(
        Date, primary_key=True
    )

    churn_probability: Mapped[Decimal] = mapped_column(
        Numeric(5, 4), nullable=False
    )

    reason_1: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    reason_2: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    reason_3: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    model_version: Mapped[str] = mapped_column(
        String(100), nullable=False
    )
