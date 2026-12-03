
import pandas as pd

from journeys.eligibility import get_eligible_customers


def test_get_eligible_customers():
    data = pd.DataFrame({
        "customer_id": ["C001", "C002", "C003", "C004"],
        "churn_probability": [0.80, 0.70, 0.90, 0.50],
        "customer_value_band": ["Gold", "Silver", "Platinum", "Gold"],
        "marketing_opt_out": [False, False, False, False]
    })

    result = get_eligible_customers(data)

    assert list(result["customer_id"]) == ["C001", "C003"]


def test_empty_eligible_customers():
    data = pd.DataFrame({
        "customer_id": ["C001"],
        "churn_probability": [0.40],
        "customer_value_band": ["Gold"],
        "marketing_opt_out": [False]
    })

    result = get_eligible_customers(data)

    assert result.empty


def test_opted_out_customers_are_excluded():
    data = pd.DataFrame({
        "customer_id": ["C001", "C002"],
        "churn_probability": [0.90, 0.85],
        "customer_value_band": ["Gold", "Platinum"],
        "marketing_opt_out": [True, False]
    })

    result = get_eligible_customers(data)

    assert list(result["customer_id"]) == ["C002"]
