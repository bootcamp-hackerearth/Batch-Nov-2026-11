
from churn.journeys.eligibility import is_eligible_for_journey
from churn.journeys.assignment import assign_control_group
from churn.journeys.eligibility import has_marketing_consent
import pytest
# F-06: Journey Eligibility

def test_gold_customer_with_high_churn_probability_is_eligible():
    customer = {
        "golden_id": "C001",
        "churn_probability": 0.75,
        "customer_value_band": "Gold"
    }
    consent_records = [
        {
            "golden_id": "C001",
            "purpose": "marketing",
            "granted": True,
            "changed_at": "2026-11-15"
        }
    ]

    assert is_eligible_for_journey(customer, consent_records) is True


def test_silver_customer_is_not_eligible():
    customer = {
        "golden_id": "C001",
        "churn_probability": 0.80,
        "customer_value_band": "Silver"
    }
    consent_records = [
        {
            "golden_id": "C001",
            "purpose": "marketing",
            "granted": True,
            "changed_at": "2026-11-15"
        }
    ]

    assert is_eligible_for_journey(customer, consent_records) is False


def test_low_churn_probability_is_not_eligible():
    customer = {
        "golden_id": "C001",
        "churn_probability": 0.45,
        "customer_value_band": "Platinum"
    }
    consent_records = [
        {
            "golden_id": "C001",
            "purpose": "marketing",
            "granted": True,
            "changed_at": "2026-11-15"
        }
    ]

    assert is_eligible_for_journey(customer, consent_records) is False


def test_platinum_customer_at_threshold_is_eligible():
    customer = {
        "golden_id": "C001",
        "churn_probability": 0.60,
        "customer_value_band": "Platinum"
    }
    consent_records = [
        {
            "golden_id": "C001",
            "purpose": "marketing",
            "granted": True,
            "changed_at": "2026-11-15"
        }
    ]

    assert is_eligible_for_journey(customer, consent_records) is True


# R-07: Marketing Consent

def test_customer_without_marketing_consent_is_not_eligible():
    customer = {
        "golden_id": "C001",
        "churn_probability": 0.85,
        "customer_value_band": "Gold"
    }
    consent_records = [
        {
            "golden_id": "C001",
            "purpose": "marketing",
            "granted": False,
            "changed_at": "2026-11-15"
        }
    ]

    assert is_eligible_for_journey(customer, consent_records) is False


def test_customer_with_other_consent_purpose_is_not_eligible():
    customer = {
        "golden_id": "C001",
        "churn_probability": 0.85,
        "customer_value_band": "Gold"
    }
    consent_records = [
        {
            "golden_id": "C001",
            "purpose": "analytics",
            "granted": True,
            "changed_at": "2026-11-15"
        }
    ]

    assert is_eligible_for_journey(customer, consent_records) is False





# F-07: Control Group Assignment

def test_control_group_percentage():
    customers = [
        {"customer_id": f"C{i}", "offer_code": "DISCOUNT10"}
        for i in range(1, 101)
    ]

    result = assign_control_group(
        customers,
        campaign_id="CMP001",
        entered_at="2026-12-03"
    )

    control = [c for c in result if c.group == "control"]
    treatment = [c for c in result if c.group == "treatment"]

    assert len(control) == 20
    assert len(treatment) == 80


def test_control_group_receives_no_offer():
    customers = [
        {"customer_id": f"C{i}", "offer_code": "DISCOUNT10"}
        for i in range(1, 11)
    ]

    result = assign_control_group(
        customers,
        campaign_id="CMP001",
        entered_at="2026-12-03"
    )

    for assignment in result:
        if assignment.group == "control":
            assert assignment.offer_code is None
        else:
            assert assignment.offer_code == "DISCOUNT10"


def test_assignment_is_reproducible():
    customers = [
        {"customer_id": f"C{i}", "offer_code": "DISCOUNT10"}
        for i in range(1, 11)
    ]

    first = assign_control_group(
        customers,
        campaign_id="CMP001",
        entered_at="2026-12-03",
        seed=42
    )

    second = assign_control_group(
        customers,
        campaign_id="CMP001",
        entered_at="2026-12-03",
        seed=42
    )

    first_result = [
        (a.customer_id, a.group, a.offer_code)
        for a in first
    ]

    second_result = [
        (a.customer_id, a.group, a.offer_code)
        for a in second
    ]

    assert first_result == second_result






def test_latest_marketing_consent_is_used():
    records = [
        {
            "golden_id": "C001",
            "purpose": "marketing",
            "granted": True,
            "changed_at": "2026-10-01"
        },
        {
            "golden_id": "C001",
            "purpose": "marketing",
            "granted": False,
            "changed_at": "2026-11-15"
        }
    ]

    assert has_marketing_consent(records, "C001") is False


def test_no_marketing_consent_returns_false():
    records = [
        {
            "golden_id": "C001",
            "purpose": "analytics",
            "granted": True,
            "changed_at": "2026-11-15"
        }
    ]

    assert has_marketing_consent(records, "C001") is False


def test_assignment_stores_campaign_details():
    customers = [
        {"customer_id": "C001", "offer_code": "DISCOUNT10"}
    ]

    result = assign_control_group(
        customers,
        campaign_id="CMP001",
        entered_at="2026-12-03"
    )

    assignment = result[0]

    assert assignment.campaign_id == "CMP001"
    assert assignment.customer_id == "C001"
    assert assignment.entered_at == "2026-12-03"
    assert assignment.retained_90d is None



def test_treatment_customer_without_offer_code():
    customers = [
        {"customer_id": f"C{i}"}
        for i in range(1, 11)
    ]

    assignments = assign_control_group(
        customers,
        campaign_id="CAMP-02",
        entered_at="2026-12-04",
        control_pct=10,
        seed=42
    )

    treatment_assignments = [
        a for a in assignments if a.group == "treatment"
    ]

    assert len(treatment_assignments) == 9
    assert all(a.offer_code is None for a in treatment_assignments)


@pytest.mark.parametrize("control_pct", [9, 51, 0, 100])
def test_invalid_control_percentage_raises_error(control_pct):
    with pytest.raises(ValueError):
        assign_control_group(
            customers=[{"customer_id": "C001"}],
            campaign_id="CAMP-03",
            entered_at="2026-12-04",
            control_pct=control_pct
        )