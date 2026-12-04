
from datetime import date

import pandas as pd

from churn_prediction_retention_workflow.journeys.journey_assignment import (
    assign_journeys,
)


def create_test_data():
    scores = pd.DataFrame({
        "customer_id": [
            "C001", "C002", "C003", "C004",
            *[f"C{i:03d}" for i in range(5, 25)],
        ],
        "churn_probability": [
            0.60, 0.90, 0.85, 0.59,
            *([0.80] * 20),
        ],
        "reason_1": [
            "price sensitivity",
            "recency",
            "category interest",
            "recency",
            *(
                ["price sensitivity", "recency",
                 "category interest", "recency"] * 5
            ),
        ],
    })

    customers = pd.DataFrame({
        "customer_id": scores["customer_id"],
        "customer_value_band": [
            "Gold", "Silver", "Platinum", "Gold",
            *(
                ["Gold", "Platinum"] * 10
            ),
        ],
        "marketing_consent": [
            True, True, False, True,
            *([True] * 20),
        ],
    })

    return scores, customers


def test_t05_journey_eligibility_rules():
    """Only high-risk, high-value, opted-in customers qualify."""

    scores, customers = create_test_data()

    result = assign_journeys(
        scores=scores,
        customers=customers,
        campaign_id="TEST_CAMPAIGN",
        entered_at=date(2025, 1, 1),
    )

    eligible_ids = set(result["customer_id"])

    # C001 qualifies: threshold is inclusive at 0.60.
    assert "C001" in eligible_ids

    # Silver customer is excluded.
    assert "C002" not in eligible_ids

    # Customer without marketing consent is excluded.
    assert "C003" not in eligible_ids

    # Customer below the 0.60 threshold is excluded.
    assert "C004" not in eligible_ids

    # All eligible customers must be Gold or Platinum
    # and have marketing consent.
    eligible_customers = customers[
        customers["customer_id"].isin(eligible_ids)
    ]

    assert eligible_customers["customer_value_band"].isin(
        ["Gold", "Platinum"]
    ).all()

    assert eligible_customers["marketing_consent"].all()


def test_t06_control_assignment_is_reproducible():
    """Same population and seed must produce identical assignments."""

    scores, customers = create_test_data()

    first_run = assign_journeys(
        scores=scores,
        customers=customers,
        campaign_id="TEST_CAMPAIGN",
        entered_at=date(2025, 1, 1),
    )

    second_run = assign_journeys(
        scores=scores,
        customers=customers,
        campaign_id="TEST_CAMPAIGN",
        entered_at=date(2025, 1, 1),
    )

    pd.testing.assert_frame_equal(first_run, second_run)


def test_t06_control_group_has_expected_size_and_no_offers():
    """20% control group receives no retention offer."""

    scores, customers = create_test_data()

    result = assign_journeys(
        scores=scores,
        customers=customers,
        campaign_id="TEST_CAMPAIGN",
        entered_at=date(2025, 1, 1),
    )

    # 21 eligible customers: C001 plus C005-C024.
    # round(21 * 0.20) = 4 control customers.
    assert len(result) == 21

    control = result[result["group"] == "control"]
    treatment = result[result["group"] == "treatment"]

    assert len(control) == 4
    assert len(treatment) == 17

    assert control["offer_code"].isna().all()
    assert treatment["offer_code"].notna().all()


def test_offer_selection_uses_customer_reason():
    """Treatment offers match the customer's top churn reason."""

    scores, customers = create_test_data()

    result = assign_journeys(
        scores=scores,
        customers=customers,
        campaign_id="TEST_CAMPAIGN",
        entered_at=date(2025, 1, 1),
    )

    treatment = result[result["group"] == "treatment"]

    for _, row in treatment.iterrows():
        if row["customer_id"] == "C001":
            assert row["offer_code"] == "DISCOUNT_OFFER"

        elif row["customer_id"] == "C005":
            assert row["offer_code"] in {
                "DISCOUNT_OFFER",
                "PURCHASE_REMINDER",
                "CATEGORY_RECOMMENDATION",
            }

