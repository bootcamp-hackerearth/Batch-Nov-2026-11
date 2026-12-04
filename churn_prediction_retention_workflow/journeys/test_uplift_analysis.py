
from datetime import date

import pandas as pd

from churn_prediction_retention_workflow.journeys.uplift_analysis import (
    measure_90_day_retention,
    calculate_uplift,
    validate_t07,
)


def test_retention_measurement():
    assignments = pd.DataFrame({
        "campaign_id": ["CAMP01", "CAMP01", "CAMP01"],
        "customer_id": ["CUST001", "CUST002", "CUST003"],
        "group": ["treatment", "control", "treatment"],
        "entered_at": [date(2025, 1, 1)] * 3,
    })

    transactions = pd.DataFrame({
        "customer_id": ["CUST001", "CUST003"],
        "transaction_date": ["2025-01-20", "2025-04-10"],
    })

    result = measure_90_day_retention(
        assignments,
        transactions,
        data_through="2025-04-01",
    )

    expected = {
        "CUST001": True,
        "CUST002": False,
        "CUST003": False,
    }

    actual = dict(
        zip(result["customer_id"], result["retained_90d"])
    )

    assert actual == expected


def test_incomplete_observation_window():
    assignments = pd.DataFrame({
        "campaign_id": ["CAMP02"],
        "customer_id": ["CUST004"],
        "group": ["treatment"],
        "entered_at": [date(2025, 3, 1)],
    })

    transactions = pd.DataFrame({
        "customer_id": ["CUST004"],
        "transaction_date": ["2025-03-15"],
    })

    try:
        measure_90_day_retention(
            assignments,
            transactions,
            data_through="2025-04-01",
        )
    except ValueError as error:
        assert "complete 90-day observation period" in str(error)
    else:
        raise AssertionError(
            "Expected an error for an incomplete observation window."
        )


def test_missing_retention_outcomes():
    sample = pd.DataFrame({
        "group": ["treatment", "control"],
        "retained_90d": [True, None],
    })

    try:
        calculate_uplift(sample)
    except ValueError as error:
        assert "Retention outcomes are incomplete" in str(error)
    else:
        raise AssertionError(
            "Expected an error for missing retention outcomes."
        )


def test_t07_uplift_calculation():
    """Verify the TDD treatment-control uplift example."""
    validate_t07()


if __name__ == "__main__":
    test_retention_measurement()
    test_incomplete_observation_window()
    test_missing_retention_outcomes()
    test_t07_uplift_calculation()

    print("\nAll uplift analysis tests completed successfully!")
