
"""PY-04 unit tests for churn/journeys.py (T-05, T-06)."""

import pytest

from churn.journeys import (
    create_campaign_assignments,
    is_eligible_for_journey,
    select_offer_code,
)


# --------------------------------------------------
# T-05: Test customer eligibility
# --------------------------------------------------

def test_is_eligible_for_journey():
    score = {"churn_probability": 0.75}

    customer = {
        "customer_id": "C001",
        "value_band": "Gold",
        "opted_out": False,
    }

    assert is_eligible_for_journey(score, customer) is True


def test_is_eligible_rejects_low_probability():
    score = {"churn_probability": 0.50}

    customer = {
        "customer_id": "C002",
        "value_band": "Gold",
        "opted_out": False,
    }

    assert is_eligible_for_journey(score, customer) is False


def test_is_eligible_rejects_ineligible_band():
    score = {"churn_probability": 0.80}

    customer = {
        "customer_id": "C003",
        "value_band": "Silver",
        "opted_out": False,
    }

    assert is_eligible_for_journey(score, customer) is False


def test_is_eligible_rejects_opted_out_customer():
    score = {"churn_probability": 0.80}

    customer = {
        "customer_id": "C004",
        "value_band": "Platinum",
        "opted_out": True,
    }

    assert is_eligible_for_journey(score, customer) is False


def test_is_eligible_accepts_exact_threshold():
    score = {"churn_probability": 0.60}

    customer = {
        "customer_id": "C005",
        "value_band": "Platinum",
        "opted_out": False,
    }

    assert is_eligible_for_journey(score, customer) is True


# --------------------------------------------------
# F-06: Test offer mapping
# --------------------------------------------------

def test_select_offer_code():
    assert select_offer_code("price") == "DISCOUNT_10"
    assert select_offer_code("category") == "CATEGORY_REC"
    assert select_offer_code("recency") == "REMINDER_VIP"
    assert select_offer_code("unknown") == "REMINDER_VIP"


# --------------------------------------------------
# T-06: Test campaign assignments
# --------------------------------------------------

def test_create_campaign_assignments():
    scores = [
        {"customer_id": "C001", "churn_probability": 0.80,
         "top_reason_category": "price"},
        {"customer_id": "C002", "churn_probability": 0.75,
         "top_reason_category": "category"},
        {"customer_id": "C003", "churn_probability": 0.90,
         "top_reason_category": "recency"},
        {"customer_id": "C004", "churn_probability": 0.40,
         "top_reason_category": "price"},
        {"customer_id": "C005", "churn_probability": 0.70,
         "top_reason_category": "price"},
    ]

    customers = [
        {"customer_id": "C001", "value_band": "Gold", "opted_out": False},
        {"customer_id": "C002", "value_band": "Gold", "opted_out": False},
        {"customer_id": "C003", "value_band": "Platinum", "opted_out": False},
        {"customer_id": "C004", "value_band": "Gold", "opted_out": False},
        {"customer_id": "C005", "value_band": "Silver", "opted_out": False},
    ]

    result = create_campaign_assignments(
        scores,
        customers,
        campaign_id="CAMPAIGN001",
        control_pct=20,
        seed=42,
    )

    assert result["campaign_id"] == "CAMPAIGN001"
    assert result["eligible"] == 3
    assert result["control"] == 1
    assert result["treatment"] == 2

    assert len(result["assignments"]) == 3

    for assignment in result["assignments"]:
        assert assignment["group"] in ("control", "treatment")
        assert assignment["entered_at"] == "2026-11-11"
        assert assignment["retained_90d"] is None

        if assignment["group"] == "control":
            assert assignment["offer_code"] is None

        else:
            assert assignment["offer_code"] is not None


def test_invalid_control_percentage():
    scores = []
    customers = []

    with pytest.raises(ValueError):
        create_campaign_assignments(
            scores,
            customers,
            campaign_id="CAMPAIGN001",
            control_pct=5,
        )

    with pytest.raises(ValueError):
        create_campaign_assignments(
            scores,
            customers,
            campaign_id="CAMPAIGN001",
            control_pct=60,
        )


def test_campaign_assignments_are_deterministic():
    scores = [
        {"customer_id": f"C{i:03}", "churn_probability": 0.80,
         "top_reason_category": "price"}
        for i in range(1, 11)
    ]

    customers = [
        {"customer_id": f"C{i:03}", "value_band": "Gold",
         "opted_out": False}
        for i in range(1, 11)
    ]

    result1 = create_campaign_assignments(
        scores, customers, "CAMPAIGN001", control_pct=20, seed=42
    )

    result2 = create_campaign_assignments(
        scores, customers, "CAMPAIGN001", control_pct=20, seed=42
    )

    assert result1["assignments"] == result2["assignments"]

def test_t05_silver_customer_is_not_eligible_at_threshold():
        score = {"churn_probability": 0.60}
        customer = {
            "customer_id": "C010",
            "value_band": "Silver",
            "opted_out": False,
        }

        assert is_eligible_for_journey(score, customer) is False


def test_r07_opted_out_gold_customer_is_excluded():
    score = {"churn_probability": 0.90}
    customer = {
        "customer_id": "C011",
        "value_band": "Gold",
        "opted_out": True,
    }

    assert is_eligible_for_journey(score, customer) is False
