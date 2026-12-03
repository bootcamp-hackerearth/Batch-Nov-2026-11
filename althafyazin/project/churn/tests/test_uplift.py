
import pytest

from churn.reporting.uplift import calculate_uplift


def test_calculate_uplift():
    result = calculate_uplift(60, 100, 40, 100)

    assert result["treatment_rate"] == pytest.approx(0.60)
    assert result["control_rate"] == pytest.approx(0.40)
    assert result["uplift"] == pytest.approx(0.20)
    assert result["ci_low"] == pytest.approx(0.061407, abs=1e-6)
    assert result["ci_high"] == pytest.approx(0.338593, abs=1e-6)

def test_zero_group_size():
    with pytest.raises(ValueError):
        calculate_uplift(10, 0, 5, 10)


def test_invalid_retained_count():
    with pytest.raises(ValueError):
        calculate_uplift(110, 100, 40, 100)
