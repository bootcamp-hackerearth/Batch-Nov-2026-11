
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import DateTime, JSON, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database.connection import Base


class ModelRegistryModel(Base):
    __tablename__ = "model_registry"

    model_version: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    trained_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    auc_test: Mapped[Decimal] = mapped_column(
        Numeric(5, 4), nullable=False
    )

    precision_top_decile: Mapped[Decimal] = mapped_column(
        Numeric(5, 4), nullable=False
    )

    features: Mapped[dict[str, Any]] = mapped_column(
        JSON, nullable=False
    )

    file_path: Mapped[str] = mapped_column(
        Text, nullable=False
    )
