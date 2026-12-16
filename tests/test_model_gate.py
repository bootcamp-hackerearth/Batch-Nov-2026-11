"""PY-02 unit tests for churn/model_gate.py (T-03, T-04)."""

from churn.model_gate import evaluate_promotion_gate, predict_baseline_churn

# TODO (PY-02 / T-03): Test predict_baseline_churn for recency_days > 60 and frequency_365d <= 2 boundaries.
# TODO (PY-02 / T-04): Test evaluate_promotion_gate promotes iff model_precision >= 1.10 * baseline_precision.
