
import pytest

from churn.journeys.eligibility import is_eligible_for_journey
from churn.journeys.assignment import (
    select_offer_code,
    create_campaign_assignments
)


# --------------------------------------------------
# F-06: Journey Eligibility
# --------------------------------------------------

def test_gold_customer_with_high_churn_probability_is_eligible():
    score = {
        "customer_id": "C001",
        "churn_probability": 0.75,
        "top_reason_category": "price"
    }

    customer = {
        "customer_id": "C001",
        "value_band": "Gold",
        "opted_out": False
    }

    assert is_eligible_for_journey(score, customer) is True


def test_silver_customer_is_not_eligible():
    score = {
        "customer_id": "C001",
        "churn_probability": 0.80
    }

    customer = {
        "customer_id": "C001",
        "value_band": "Silver",
        "opted_out": False
    }

    assert is_eligible_for_journey(score, customer) is False


def test_low_churn_probability_is_not_eligible():
    score = {
        "customer_id": "C001",
        "churn_probability": 0.45
    }

    customer = {
        "customer_id": "C001",
        "value_band": "Platinum",
        "opted_out": False
    }

    assert is_eligible_for_journey(score, customer) is False


def test_platinum_customer_at_threshold_is_eligible():
    score = {
        "customer_id": "C001",
        "churn_probability": 0.60
    }

    customer = {
        "customer_id": "C001",
        "value_band": "Platinum",
        "opted_out": False
    }

    assert is_eligible_for_journey(score, customer) is True


def test_opted_out_customer_is_not_eligible():
    score = {
        "customer_id": "C001",
        "churn_probability": 0.85
    }

    customer = {
        "customer_id": "C001",
        "value_band": "Gold",
        "opted_out": True
    }

    assert is_eligible_for_journey(score, customer) is False


def test_custom_min_probability_is_respected():
    score = {
        "customer_id": "C001",
        "churn_probability": 0.70
    }

    customer = {
        "customer_id": "C001",
        "value_band": "Gold",
        "opted_out": False
    }

    assert is_eligible_for_journey(
        score,
        customer,
        min_probability=0.80
    ) is False


# --------------------------------------------------
# F-07: Offer Selection
# --------------------------------------------------

def test_price_reason_selects_discount_offer():
    assert select_offer_code("price") == "DISCOUNT_10"


def test_category_reason_selects_category_offer():
    assert select_offer_code("category") == "CATEGORY_REC"


def test_recency_reason_selects_reminder_offer():
    assert select_offer_code("recency") == "REMINDER_VIP"


def test_invalid_reason_raises_error():
    with pytest.raises(ValueError):
        select_offer_code("unknown")


# --------------------------------------------------
# F-07: Campaign Assignment
# --------------------------------------------------

def create_test_data():
    scores = []
    customers = []

    for i in range(1, 101):
        customer_id = f"C{i:03d}"

        scores.append({
            "customer_id": customer_id,
            "churn_probability": 0.75,
            "top_reason_category": "price"
        })

        customers.append({
            "customer_id": customer_id,
            "value_band": "Gold",
            "opted_out": False
        })

    return scores, customers


def test_control_group_percentage():
    scores, customers = create_test_data()

    result = create_campaign_assignments(
        scores,
        customers,
        campaign_id="CMP001"
    )

    assert result["eligible"] == 100
    assert result["control"] == 20
    assert result["treatment"] == 80


def test_control_group_receives_no_offer():
    scores, customers = create_test_data()

    result = create_campaign_assignments(
        scores,
        customers,
        campaign_id="CMP001"
    )

    for assignment in result["assignments"]:
        if assignment["group"] == "control":
            assert assignment["offer_code"] is None


def test_treatment_group_receives_correct_offer():
    scores, customers = create_test_data()

    result = create_campaign_assignments(
        scores,
        customers,
        campaign_id="CMP001"
    )

    treatment = [
        assignment
        for assignment in result["assignments"]
        if assignment["group"] == "treatment"
    ]

    assert len(treatment) == 80

    assert all(
        assignment["offer_code"] == "DISCOUNT_10"
        for assignment in treatment
    )


def test_assignment_is_reproducible():
    scores, customers = create_test_data()

    first = create_campaign_assignments(
        scores,
        customers,
        campaign_id="CMP001",
        seed=42
    )

    second = create_campaign_assignments(
        scores,
        customers,
        campaign_id="CMP001",
        seed=42
    )

    assert first["assignments"] == second["assignments"]


def test_opted_out_customer_is_excluded():
    scores, customers = create_test_data()

    customers[0]["opted_out"] = True

    result = create_campaign_assignments(
        scores,
        customers,
        campaign_id="CMP001"
    )

    assert result["eligible"] == 99


def test_customer_without_matching_profile_is_excluded():
    scores, customers = create_test_data()

    customers.pop(0)

    result = create_campaign_assignments(
        scores,
        customers,
        campaign_id="CMP001"
    )

    assert result["eligible"] == 99


def test_assignment_stores_campaign_details():
    scores = [{
        "customer_id": "C001",
        "churn_probability": 0.90,
        "top_reason_category": "recency"
    }]

    customers = [{
        "customer_id": "C001",
        "value_band": "Platinum",
        "opted_out": False
    }]

    result = create_campaign_assignments(
        scores,
        customers,
        campaign_id="CMP001",
        control_pct=10,
        seed=42,
        entered_at="2026-12-04"
    )

    assignment = result["assignments"][0]

    assert result["campaign_id"] == "CMP001"
    assert assignment["customer_id"] == "C001"
    assert assignment["entered_at"] == "2026-12-04"
    assert assignment["retained_90d"] is None


# --------------------------------------------------
# R-05 / R-07: Validation and Control Rules
# --------------------------------------------------

@pytest.mark.parametrize("control_pct", [5, 9, 51, 100, 0])
def test_invalid_control_percentage_raises_error(control_pct):
    scores, customers = create_test_data()

    with pytest.raises(
        ValueError,
        match="control_pct must be between 10 and 50"
    ):
        create_campaign_assignments(
            scores,
            customers,
            campaign_id="CMP001",
            control_pct=control_pct
        )
