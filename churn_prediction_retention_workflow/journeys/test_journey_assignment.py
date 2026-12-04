
from datetime import date

import pandas as pd

from churn_prediction_retention_workflow.journeys.uplift_analysis import (
    measure_90_day_retention,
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

    print("90-day retention measurement: PASSED")
    print(result[["customer_id", "retained_90d"]])


if __name__ == "__main__":
    test_retention_measurement()
