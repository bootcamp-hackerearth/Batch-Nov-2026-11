
from datetime import date

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.connection import Base


class JourneyAssignmentModel(Base):
    __tablename__ = "journey_assignment"

    __table_args__ = (
        CheckConstraint(
            "`group` IN ('treatment', 'control')",
            name="ck_journey_assignment_group",
        ),
    )

    campaign_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    customer_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    group: Mapped[str] = mapped_column(
        "group", String(20), nullable=False
    )

    offer_code: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    entered_at: Mapped[date] = mapped_column(
        Date, nullable=False
    )

    retained_90d: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True
    )
