
from datetime import datetime
from journeys.assign import JourneyAssignment


def test_journey_assignment():
    assignment = JourneyAssignment(
        campaign_id="CAMP01",
        customer_id="C101",
        group="treatment",
        offer_code="OFFER10",
        entered_at=datetime(2026, 12, 1, 10, 30),
        retained_90d=None
    )

    assert assignment.campaign_id == "CAMP01"
    assert assignment.customer_id == "C101"
    assert assignment.group == "treatment"
    assert assignment.offer_code == "OFFER10"
    assert assignment.retained_90d is None


def test_control_group_assignment():
    assignment = JourneyAssignment(
        campaign_id="CAMP01",
        customer_id="C102",
        group="control",
        offer_code=None,
        entered_at=datetime(2026, 12, 1, 10, 30),
        retained_90d=1
    )

    assert assignment.group == "control"
    assert assignment.offer_code is None
