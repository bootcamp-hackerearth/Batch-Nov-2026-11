"""PY-02 unit tests for churn/model_gate.py (T-03, T-04)."""

import pytest

from churn.model_gate import evaluate_promotion_gate, predict_baseline_churn


# T-03: Baseline churn heuristic tests

@pytest.mark.parametrize(
    "recency_days, frequency_365d, expected",
    [
        (61, 2, True),
        (90, 1, True),
        (60, 2, False),
        (61, 3, False),
        (30, 1, False),
        (100, 0, True),
    ],
)
def test_predict_baseline_churn(recency_days, frequency_365d, expected):
    feature_row = {
        "recency_days": recency_days,
        "frequency_365d": frequency_365d,
    }
    assert predict_baseline_churn(feature_row) is expected


# T-04: Model promotion gate tests

def test_model_promoted_at_exact_threshold():
    result = evaluate_promotion_gate(0.55, 0.50)
    assert result["promoted"] is True
    assert result["lift_ratio"] == 1.1


def test_model_promoted_above_threshold():
    result = evaluate_promotion_gate(0.60, 0.50)
    assert result["promoted"] is True
    assert result["lift_ratio"] == 1.2


def test_model_not_promoted_below_threshold():
    result = evaluate_promotion_gate(0.54, 0.50)
    assert result["promoted"] is False
    assert result["lift_ratio"] == 1.08


@pytest.mark.parametrize("baseline_precision", [0.0, -0.10])
def test_invalid_baseline_precision(baseline_precision):
    with pytest.raises(ValueError):
        evaluate_promotion_gate(0.60, baseline_precision)


def test_acceptance_example_promoted():
    result = evaluate_promotion_gate(0.31, 0.28)
    assert result["lift_ratio"] == 1.1071
    assert result["promoted"] is True


def test_acceptance_example_not_promoted():
    result = evaluate_promotion_gate(0.29, 0.28)
    assert result["lift_ratio"] == 1.0357
    assert result["promoted"] is False


def test_promotion_result_contains_required_keys():
    result = evaluate_promotion_gate(0.60, 0.50)
    assert set(result.keys()) == {
        "promoted",
        "lift_ratio",
        "model_precision",
        "baseline_precision",
    }
