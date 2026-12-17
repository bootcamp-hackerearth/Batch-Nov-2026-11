"""PY-02: Baseline Churn Heuristic & Model Promotion Gate (F-03, R-03 | Tests: T-03, T-04)."""

from churn.config import PROMOTION_LIFT


def predict_baseline_churn(feature_row: dict) -> bool:
    """Predict churn using the simple rule-based baseline heuristic (F-03, T-03).

    Inputs:
        feature_row: Feature dict containing `recency_days` (int) and `frequency_365d` (int).

    Returns:
        `True` if `recency_days > 60` AND `frequency_365d <= 2`, else `False`.
    """
    # TODO (PY-02):
    # 1. Read `recency_days` and `frequency_365d` from `feature_row`.
    # 2. Return `feature_row["recency_days"] > 60 and feature_row["frequency_365d"] <= 2`.
    return False  # placeholder stub


def evaluate_promotion_gate(model_precision: float, baseline_precision: float) -> dict:
    """Evaluate whether a candidate model beats the baseline by >= PROMOTION_LIFT (R-03, T-04).

    Inputs:
        model_precision: Candidate model top-decile precision (float).
        baseline_precision: Baseline heuristic top-decile precision (float).

    Returns:
        Dict with keys: `promoted` (bool), `lift_ratio` (float),
        `model_precision` (float), `baseline_precision` (float).
    """
    # TODO (PY-02):
    # 1. Handle `baseline_precision <= 0` safely (avoid ZeroDivisionError).
    # 2. Compute `lift_ratio = round(model_precision / baseline_precision, 4)`.
    # 3. Set `promoted = model_precision >= PROMOTION_LIFT * baseline_precision`.
    return {
        "promoted": False,
        "lift_ratio": 0.0,
        "model_precision": model_precision,
        "baseline_precision": baseline_precision,
    }
