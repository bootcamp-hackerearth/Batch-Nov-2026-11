from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from Adwaid.churn.config import SCORE_THRESHOLD
from Adwaid.churn.extensions import db
from Adwaid.churn.models.model_registry import ModelRegistry
from Adwaid.churn.models.score import Score
from Adwaid.churn.models.snapshot_feature import SnapshotFeature

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = ROOT / "data" / "churn_model.joblib"
DEFAULT_FEATURES = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "share_discount_orders_90d",
    "email_open_rate_90d",
    "app_sessions_30d",
]


def get_latest_model_metrics() -> dict[str, Any] | None:
    latest = (
        ModelRegistry.query.order_by(
            ModelRegistry.trained_at.desc(),
            ModelRegistry.model_version.desc(),
        ).first()
    )
    if latest is None:
        return None

    return {
        "model_version": latest.model_version,
        "trained_at": latest.trained_at.isoformat() if latest.trained_at else None,
        "auc_test": float(latest.auc_test) if latest.auc_test is not None else None,
        "precision_top_decile": (
            float(latest.precision_top_decile)
            if latest.precision_top_decile is not None
            else None
        ),
        "features": latest.features or DEFAULT_FEATURES,
    }


def _build_top_reasons(row: SnapshotFeature, features: list[str]) -> tuple[str, str, str]:
    signals: list[tuple[float, str]] = []

    if row.recency_days is not None:
        signals.append((float(row.recency_days) / 60.0, f"recency_days={row.recency_days}"))
    if row.frequency_365d is not None:
        signals.append((max(0.0, 5.0 - float(row.frequency_365d)), f"frequency_365d={row.frequency_365d}"))
    if row.share_discount_orders_90d is not None:
        signals.append(
            (float(row.share_discount_orders_90d) * 2.0, f"share_discount_orders_90d={row.share_discount_orders_90d}")
        )
    if row.email_open_rate_90d is not None:
        signals.append(
            (max(0.0, 1.0 - float(row.email_open_rate_90d)), f"email_open_rate_90d={row.email_open_rate_90d}")
        )
    if row.app_sessions_30d is not None:
        signals.append((max(0.0, 10.0 - float(row.app_sessions_30d)) / 2.0, f"app_sessions_30d={row.app_sessions_30d}"))

    signals.sort(key=lambda item: item[0], reverse=True)
    reasons = [label for _, label in signals[:3]]
    while len(reasons) < 3:
        reasons.append(f"feature={features[len(reasons) % len(features)]}")
    return reasons[0], reasons[1], reasons[2]


def score_latest_snapshots(
    
    
    snapshot_date: date | None = None,
    model_path: Path = DEFAULT_MODEL_PATH,
) -> dict[str, Any]:
    latest_model = (
        ModelRegistry.query.order_by(
            ModelRegistry.trained_at.desc(),
            ModelRegistry.model_version.desc(),
        ).first()
    )
    if latest_model is None:
        raise ValueError("No promoted model found in model_registry.")

    artifact_path = Path(latest_model.file_path) if latest_model.file_path else model_path
    if not artifact_path.exists():
        raise FileNotFoundError(f"Model artifact not found: {artifact_path}")

    target_date = snapshot_date
    if target_date is None:
        latest_snap = SnapshotFeature.query.order_by(SnapshotFeature.snapshot_date.desc()).first()
        if latest_snap is None:
            return {"scored_count": 0, "model_version": latest_model.model_version, "score_date": None}
        target_date = latest_snap.snapshot_date

    rows = SnapshotFeature.query.filter_by(snapshot_date=target_date).all()
    if not rows:
        return {
            "scored_count": 0,
            "model_version": latest_model.model_version,
            "score_date": target_date.isoformat(),
        }

    saved = joblib.load(artifact_path)
    model = saved["model"] if isinstance(saved, dict) and "model" in saved else saved
    features = (
        saved["features"]
        if isinstance(saved, dict) and saved.get("features")
        else (latest_model.features or DEFAULT_FEATURES)
    )

    records = [
        {
            col: (float(getattr(r, col)) if getattr(r, col) is not None else np.nan)
            for col in features
        }
        for r in rows
    ]
    X = pd.DataFrame(records, columns=features).fillna(0)
    probs = model.predict_proba(X)[:, 1]

    for row, prob in zip(rows, probs):
        r1, r2, r3 = _build_top_reasons(row, features)
        prob_dec = Decimal(f"{float(np.clip(prob, 0.0, 1.0)):.4f}")

        existing = db.session.get(Score, (row.customer_id, target_date))
        if existing is None:
            db.session.add(
                Score(
                    customer_id=row.customer_id,
                    score_date=target_date,
                    churn_probability=prob_dec,
                    reason_1=r1,
                    reason_2=r2,
                    reason_3=r3,
                    model_version=latest_model.model_version,
                )
            )
        else:
            existing.churn_probability = prob_dec
            existing.reason_1 = r1
            existing.reason_2 = r2
            existing.reason_3 = r3
            existing.model_version = latest_model.model_version

    db.session.commit()
    return {
        "scored_count": len(rows),
        "model_version": latest_model.model_version,
        "score_date": target_date.isoformat(),
    }


def _parse_churn_label(value: Any) -> bool | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "1", "yes"}:
            return True
        if normalized in {"false", "0", "no"}:
            return False
    return None


def get_customer_score(customer_id: str) -> dict[str, Any] | None:
    snapshot = (
        SnapshotFeature.query.filter_by(customer_id=customer_id)
        .order_by(SnapshotFeature.snapshot_date.desc())
        .first()
    )
    if snapshot is None:
        return None

    score_row = (
        Score.query.filter_by(customer_id=customer_id)
        .order_by(Score.score_date.desc())
        .first()
    )
    if score_row is None:
        return None

    is_churned = _parse_churn_label(snapshot.label_churn)
    prob = (
        float(score_row.churn_probability)
        if score_row.churn_probability is not None
        else None
    )
    is_at_risk = (prob >= SCORE_THRESHOLD) if prob is not None else None

    return {
        "customer_id": score_row.customer_id,
        "score_date": score_row.score_date.isoformat() if score_row.score_date else None,
        "churn_probability": prob,
        "threshold": SCORE_THRESHOLD,
        "is_at_risk": is_at_risk,
        "risk_level": (
            "high" if is_at_risk is True else "low" if is_at_risk is False else "unknown"
        ),
        "churn_status": (
            "churned" if is_churned is True else "retained" if is_churned is False else "unknown"
        ),
        "model_version": score_row.model_version,
        "reasons": [
            r for r in (score_row.reason_1, score_row.reason_2, score_row.reason_3) if r
        ],
    }