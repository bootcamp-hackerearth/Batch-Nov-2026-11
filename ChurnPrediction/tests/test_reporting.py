
import pandas as pd
import pytest

from reporting.uplift import calculate_uplift
from reporting.guardrail import check_offer_guardrail


@pytest.mark.parametrize(
    "groups, retained, treatment, control, uplift",
    [
        (["Treatment", "Treatment", "Control", "Control"], [1, 1, 1, 0], 1.0, 0.5, 0.5),
        (["Treatment", "Control"], [1, 1], 1.0, 1.0, 0.0),
        (["Treatment", "Treatment"], [1, 0], 0.5, 0.0, 0.5),
    ],
)
def test_uplift_calculation(groups, retained, treatment, control, uplift):
    data = pd.DataFrame({
        "group": groups,
        "retained_90d": retained,
    })

    result = calculate_uplift(data)

    assert result["treatment_retention"] == treatment
    assert result["control_retention"] == control
    assert result["uplift"] == uplift
    assert "ci_low" in result
    assert "ci_high" in result


def test_offer_guardrail():
    data = pd.DataFrame({
        "risk_score": [1.0, 0.5],
        "twelve_month_spend": [10000, 10000],
        "offer_cost": [500, 500],
    })

    result = check_offer_guardrail(data)
    assert result["offer_approved"].tolist() == [True, False]


def test_offer_cost_exactly_at_guardrail():
    data = pd.DataFrame({
        "risk_score": [1.0],
        "twelve_month_spend": [10000],
        "offer_cost": [800],
    })

    result = check_offer_guardrail(data)

    assert result.loc[0, "max_allowed_offer_cost"] == 800
    assert result.loc[0, "offer_approved"] == True