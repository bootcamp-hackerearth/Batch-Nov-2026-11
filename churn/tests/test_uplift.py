"""Unit tests for F-08 uplift with 95% confidence interval."""

import pytest

from churn.reporting.uplift import compute_uplift_ci


def test_compute_uplift_ci_values() -> None:
    records = (
        [{"group": "treatment", "retained_90d": True}] * 65
        + [{"group": "treatment", "retained_90d": False}] * 35
        + [{"group": "control", "retained_90d": True}] * 50
        + [{"group": "control", "retained_90d": False}] * 50
        + [{"group": "control", "retained_90d": None}] * 5
    )
    res = compute_uplift_ci(records)
    assert res.n_treatment == 100
    assert res.n_control == 100
    assert res.treatment_rate == 0.65
    assert res.control_rate == 0.50
    assert res.uplift == 0.15
    assert res.ci_low < res.uplift < res.ci_high


def test_compute_uplift_ci_requires_both_cohorts() -> None:
    with pytest.raises(ValueError):
        compute_uplift_ci([{"group": "treatment", "retained_90d": True}])
