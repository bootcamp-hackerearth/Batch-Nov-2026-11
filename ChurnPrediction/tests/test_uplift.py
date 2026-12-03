import pytest
from reporting.uplift import calculate_uplift
from datetime import datetime
from journeys.assign import JourneyAssignment
from reporting.uplift import generate_uplift_report

def test_calculate_uplift():
    result = calculate_uplift(
        retained_treatment=180,
        n_t=1000,
        retained_control=150,
        n_c=1000
    )

    assert result["treatment_rate"] == pytest.approx(0.18)
    assert result["control_rate"] == pytest.approx(0.15)
    assert result["uplift"] == pytest.approx(0.030)
    assert result["ci_low"] == pytest.approx(-0.003, abs=0.001)
    assert result["ci_high"] == pytest.approx(0.063, abs=0.001)

def test_invalid_group_size():
    with pytest.raises(ValueError):
        calculate_uplift(180, 0, 150, 1000)

def test_invalid_retention_count():
    with pytest.raises(ValueError):
        calculate_uplift(1100, 1000, 150, 1000)

def test_generate_uplift_report():
    assignments = []

    for i in range(10):
        assignments.append(
            JourneyAssignment(
                campaign_id="CAMP001",
                customer_id=f"T{i}",
                group="treatment",
                offer_code="OFFER01",
                entered_at=datetime(2026, 1, 1),
                retained_90d=1 if i < 6 else 0
            )
        )

    for i in range(10):
        assignments.append(
            JourneyAssignment(
                campaign_id="CAMP001",
                customer_id=f"C{i}",
                group="control",
                offer_code=None,
                entered_at=datetime(2026, 1, 1),
                retained_90d=1 if i < 3 else 0
            )
        )

    result = generate_uplift_report(assignments)

    assert result["treatment_rate"] == pytest.approx(0.60)
    assert result["control_rate"] == pytest.approx(0.30)
    assert result["uplift"] == pytest.approx(0.30)


def test_generate_uplift_report_ignores_pending_outcomes():
    assignments = [
        JourneyAssignment(
            campaign_id="CAMP001",
            customer_id="T1",
            group="treatment",
            offer_code="OFFER01",
            entered_at=datetime(2026, 1, 1),
            retained_90d=1
        ),
        JourneyAssignment(
            campaign_id="CAMP001",
            customer_id="T2",
            group="treatment",
            offer_code="OFFER01",
            entered_at=datetime(2026, 1, 1),
            retained_90d=None
        ),
        JourneyAssignment(
            campaign_id="CAMP001",
            customer_id="C1",
            group="control",
            offer_code=None,
            entered_at=datetime(2026, 1, 1),
            retained_90d=0
        )
    ]

    result = generate_uplift_report(assignments)

    assert result["treatment_rate"] == pytest.approx(1.0)
    assert result["control_rate"] == pytest.approx(0.0)