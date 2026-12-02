
import pandas as pd


def calculate_churn_label(
    transactions: pd.DataFrame,
    snapshot_date: str
) -> pd.DataFrame:

    required_columns = {"customer_id", "purchase_date"}

    if not required_columns.issubset(transactions.columns):
        raise ValueError("Transactions must contain customer_id and purchase_date.")

    data = transactions.copy()
    data["purchase_date"] = pd.to_datetime(
        data["purchase_date"], errors="coerce"
    )

    data = data.dropna(subset=["customer_id", "purchase_date"])

    snapshot = pd.Timestamp(snapshot_date)
    history_start = snapshot - pd.Timedelta(days=365)
    future_end = snapshot + pd.Timedelta(days=90)

    # Ensure the observation window is complete
    if data.empty or data["purchase_date"].max() < future_end:
        raise ValueError(
            "Transaction data must cover the complete 90-day "
            "period after the snapshot date."
        )

    historical = data[
        (data["purchase_date"] > history_start) &
        (data["purchase_date"] <= snapshot)
    ]

    future = data[
        (data["purchase_date"] > snapshot) &
        (data["purchase_date"] <= future_end)
    ]

    historical_customers = historical["customer_id"].unique()
    future_customers = set(future["customer_id"])

    results = pd.DataFrame({
        "customer_id": historical_customers,
        "label_churn": [
            customer not in future_customers
            for customer in historical_customers
        ]
    })

    return results
