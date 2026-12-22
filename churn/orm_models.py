"""Central SQLAlchemy ORM models for RET-CP-05 MySQL tables."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)

from churn.extensions import db


class SnapshotFeature(db.Model):
    """ORM model for `snapshot_feature` table."""

    __tablename__ = "snapshot_feature"

    id = db.Column(Integer, primary_key=True, autoincrement=True)
    customer_id = db.Column(String(64), nullable=False, index=True)
    snapshot_date = db.Column(String(10), nullable=False, index=True)
    recency_days = db.Column(Integer, nullable=False)
    frequency_365d = db.Column(Integer, nullable=False)
    monetary_365d = db.Column(Float, nullable=False)
    avg_basket_365d = db.Column(Float, nullable=False)
    share_discount_orders_90d = db.Column(Float, nullable=False)
    email_open_rate_90d = db.Column(Float, nullable=False)
    app_sessions_30d = db.Column(Integer, nullable=False)
    loyalty_points_balance = db.Column(Integer, nullable=False)
    label_churn = db.Column(Integer, nullable=False)

    __table_args__ = (
        UniqueConstraint("customer_id", "snapshot_date", name="uq_snapshot_customer_date"),
        CheckConstraint("recency_days >= 0", name="chk_snapshot_recency_nonneg"),
        CheckConstraint("frequency_365d >= 0", name="chk_snapshot_freq_nonneg"),
        CheckConstraint("label_churn IN (0, 1)", name="chk_snapshot_label_churn"),
        Index("ix_snapshot_customer_date", "customer_id", "snapshot_date"),
    )

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "snapshot_date": self.snapshot_date,
            "recency_days": self.recency_days,
            "frequency_365d": self.frequency_365d,
            "monetary_365d": self.monetary_365d,
            "avg_basket_365d": self.avg_basket_365d,
            "share_discount_orders_90d": self.share_discount_orders_90d,
            "email_open_rate_90d": self.email_open_rate_90d,
            "app_sessions_30d": self.app_sessions_30d,
            "loyalty_points_balance": self.loyalty_points_balance,
            "label_churn": self.label_churn,
        }


class ModelRegistry(db.Model):
    """ORM model for `model_registry` table."""

    __tablename__ = "model_registry"

    id = db.Column(Integer, primary_key=True, autoincrement=True)
    model_version = db.Column(String(64), nullable=False, unique=True)
    trained_at = db.Column(String(32), nullable=False)
    auc_test = db.Column(Float, nullable=False)
    precision_top_decile = db.Column(Float, nullable=False)
    features_json = db.Column(Text, nullable=False)
    file_path = db.Column(String(255), nullable=False)
    is_active = db.Column(Boolean, nullable=False, default=True)

    scores = db.relationship("Score", back_populates="model", lazy="dynamic")

    __table_args__ = (
        CheckConstraint("auc_test >= 0.0 AND auc_test <= 1.0", name="chk_model_auc_range"),
        CheckConstraint(
            "precision_top_decile >= 0.0 AND precision_top_decile <= 1.0",
            name="chk_model_precision_range",
        ),
    )

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

    @property
    def features(self) -> list[str]:
        return list(json.loads(self.features_json))

    @features.setter
    def features(self, value: list[str]) -> None:
        self.features_json = json.dumps(value)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "model_version": self.model_version,
            "trained_at": self.trained_at,
            "auc_test": self.auc_test,
            "precision_top_decile": self.precision_top_decile,
            "features": self.features,
            "file_path": self.file_path,
            "is_active": self.is_active,
        }


class Score(db.Model):
    """ORM model for `score` table."""

    __tablename__ = "score"

    id = db.Column(Integer, primary_key=True, autoincrement=True)
    customer_id = db.Column(String(64), nullable=False, index=True)
    score_date = db.Column(String(10), nullable=False, index=True)
    churn_probability = db.Column(Float, nullable=False)
    reason_1 = db.Column(String(255), nullable=False, default="")
    reason_2 = db.Column(String(255), nullable=False, default="")
    reason_3 = db.Column(String(255), nullable=False, default="")
    model_version = db.Column(
        String(64),
        ForeignKey("model_registry.model_version", ondelete="RESTRICT"),
        nullable=False,
    )

    model = db.relationship("ModelRegistry", back_populates="scores")

    __table_args__ = (
        UniqueConstraint(
            "customer_id",
            "score_date",
            "model_version",
            name="uq_score_customer_date_version",
        ),
        CheckConstraint(
            "churn_probability >= 0.0 AND churn_probability <= 1.0",
            name="chk_score_prob_range",
        ),
        Index("ix_score_customer_date", "customer_id", "score_date"),
    )

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "score_date": self.score_date,
            "churn_probability": self.churn_probability,
            "reasons": [self.reason_1, self.reason_2, self.reason_3],
            "model_version": self.model_version,
        }


class JourneyAssignment(db.Model):
    """ORM model for `journey_assignment` table."""

    __tablename__ = "journey_assignment"

    id = db.Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = db.Column(String(64), nullable=False, index=True)
    customer_id = db.Column(String(64), nullable=False, index=True)
    cohort_group = db.Column("group", String(16), nullable=False)
    offer_code = db.Column(String(64), nullable=True)
    entered_at = db.Column(String(10), nullable=False)
    retained_90d = db.Column(Boolean, nullable=True)

    __table_args__ = (
        UniqueConstraint("campaign_id", "customer_id", name="uq_journey_campaign_customer"),
        CheckConstraint(
            "cohort_group IN ('treatment', 'control')" if False else '"group" IN (\'treatment\', \'control\')',
            name="chk_journey_group",
        ),
    )

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "campaign_id": self.campaign_id,
            "customer_id": self.customer_id,
            "group": self.cohort_group,
            "offer_code": self.offer_code,
            "entered_at": self.entered_at,
            "retained_90d": self.retained_90d,
        }


__all__ = [
    "SnapshotFeature",
    "Score",
    "JourneyAssignment",
    "ModelRegistry",
]
