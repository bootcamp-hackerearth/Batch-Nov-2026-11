"""PY-02: Baseline Churn Heuristic & Model Promotion Gate (F-03, R-03 | Tests: T-03, T-04)."""

from churn.config import PROMOTION_LIFT


def predict_baseline_churn(feature_row: dict) -> bool:
    """Predict churn using the simple rule-based baseline heuristic."""
    return (
        feature_row["recency_days"] > 60
        and feature_row["frequency_365d"] <= 2
    )


def evaluate_promotion_gate(model_precision: float, baseline_precision: float) -> dict:
    """Evaluate whether a candidate model beats the baseline by PROMOTION_LIFT.

    Raises:
        ValueError: If baseline_precision is zero or negative.
    """
    if baseline_precision <= 0:
        raise ValueError("baseline_precision must be greater than 0")

    lift_ratio = round(model_precision / baseline_precision, 4)
    promoted = model_precision >= PROMOTION_LIFT * baseline_precision

    return {
        "promoted": promoted,
        "lift_ratio": lift_ratio,
        "model_precision": model_precision,
        "baseline_precision": baseline_precision,
    }
