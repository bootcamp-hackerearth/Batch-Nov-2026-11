import pandas as pd
import pytest
from journeys.eligibility import check_journey_eligibility
from journeys.assign import assign_customer_groups

@pytest.mark.parametrize(
    "risk_score, value_band, expected",
    [
        (0.8, "Gold", True),
        (0.7, "Silver", False),
        (0.5, "Platinum", False),
        (0.60, "Gold", True),
    ],
)
def test_journey_eligibility(risk_score, value_band, expected):
    data = pd.DataFrame({
        "risk_score": [risk_score],
        "customer_value_band": [value_band],
    })

    result = check_journey_eligibility(data)
    assert result.loc[0, "journey_eligible"] == expected

def test_customer_group_assignment():
    data = pd.DataFrame({
        "journey_eligible": [True, True, False],
    })

    result = assign_customer_groups(data)

    assert result["group"].isin(
        ["Treatment", "Control", "Not Eligible"]
    ).all()
    assert result.loc[2, "group"] == "Not Eligible"


def test_ineligible_customers_not_assigned():
    data = pd.DataFrame({
        "journey_eligible": [False, False],
    })

    result = assign_customer_groups(data)

    assert result["group"].tolist() == [
        "Not Eligible", "Not Eligible"
    ]