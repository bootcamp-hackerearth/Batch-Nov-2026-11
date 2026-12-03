import pandas as pd
from datetime import datetime
import pytest
from journeys.assign import assign_control_group


def test_assign_control_group():
    customers = pd.DataFrame({
        "customer_id": [f"C{i:03d}" for i in range(100)]
    })

    assignments = assign_control_group(
        eligible_customers=customers,
        campaign_id="CAMP001",
        entered_at=datetime(2026, 12, 3)
    )

    control = [a for a in assignments if a.group == "control"]
    treatment = [a for a in assignments if a.group == "treatment"]

    assert len(control) == 20
    assert len(treatment) == 80
    assert all(a.offer_code is None for a in control)
    assert all(a.offer_code is not None for a in treatment)
    assert all(not a.reminder_allowed for a in control)
    assert all(a.reminder_allowed for a in treatment)


def test_control_group_reproducibility():
    customers = pd.DataFrame({
        "customer_id": [f"C{i:03d}" for i in range(20)]
    })

    first = assign_control_group(
        customers, "CAMP001", datetime(2026, 12, 3)
    )

    second = assign_control_group(
        customers, "CAMP001", datetime(2026, 12, 3)
    )

    assert first == second

def test_allowed_control_percentages():
    customers = pd.DataFrame({
        "customer_id": [f"C{i:03d}" for i in range(100)]
    })

    for percentage in [10, 20, 50]:
        assignments = assign_control_group(
            customers,
            "CAMP001",
            datetime(2026, 12, 3),
            control_pct=percentage
        )

        control = [a for a in assignments if a.group == "control"]

        assert len(control) == percentage


@pytest.mark.parametrize("percentage", [0, 5, 9, 51, 60, 100])
def test_invalid_control_percentages(percentage):
    customers = pd.DataFrame({
        "customer_id": ["C001", "C002"]
    })

    with pytest.raises(ValueError):
        assign_control_group(
            customers,
            "CAMP001",
            datetime(2026, 12, 3),
            control_pct=percentage
        )