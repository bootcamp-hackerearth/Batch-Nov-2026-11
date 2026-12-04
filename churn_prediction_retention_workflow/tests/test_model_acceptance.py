
import pandas as pd
import pytest

from churn_prediction_retention_workflow.models.baseline import (
    predict_baseline_churn,
)
from churn_prediction_retention_workflow.models.promotion import (
    evaluate_promotion,
)


def test_t03_baseline_churn_rule():
    customers = pd.DataFrame({
        "customer_id": ["C001", "C002", "C003"],
        "recency_days": [75, 50, 75],
        "frequency_365d": [2, 2, 3],
    })

    result = predict_baseline_churn(customers)

    predictions = result.set_index("customer_id")[
        "baseline_churn_prediction"
    ]

    assert predictions["C001"] == True
    assert predictions["C002"] == False
    assert predictions["C003"] == False


def test_t04_promotion_gate_accepts_required_lift():
    result = evaluate_promotion(
        model_precision=0.31,
        baseline_precision=0.28,
    )

    assert result["promoted"] is True
    assert result["promotion_lift"] == pytest.approx(1.107142857)
    assert result["required_precision"] == pytest.approx(0.308)


def test_t04_promotion_gate_rejects_insufficient_lift():
    result = evaluate_promotion(
        model_precision=0.29,
        baseline_precision=0.28,
    )

    assert result["promoted"] is False
    assert result["promotion_lift"] == pytest.approx(1.035714286)


def test_promotion_gate_rejects_zero_baseline_precision():
    result = evaluate_promotion(
        model_precision=0.50,
        baseline_precision=0.0,
    )

    assert result["promoted"] is False
    assert result["promotion_lift"] is None
