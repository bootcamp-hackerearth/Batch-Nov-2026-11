import pytest
from Adwaid.churn.reporting.uplift import calculate_uplift


def test_t07_uplift_example():

    result = calculate_uplift(
        treatment_retained=180,
        treatment_total=1000,
        control_retained=150,
        control_total=1000
    )

    assert result["treatment_rate"] == pytest.approx(0.18)
    assert result["control_rate"] == pytest.approx(0.15)
    assert result["uplift"] == pytest.approx(0.030)
    assert result["pooled_p"] == pytest.approx(0.165)

    assert result["ci_low"] == pytest.approx(-0.003, abs=0.001)
    assert result["ci_high"] == pytest.approx(0.063, abs=0.001)