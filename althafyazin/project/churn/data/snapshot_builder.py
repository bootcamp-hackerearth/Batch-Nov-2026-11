
import pandas as pd

from churn.config import ACTIVE_DAYS
from churn.data.mysql_loader import load_source_data
from churn.features.features import calculate_customer_features
from churn.features.label import calculate_churn_label


def generate_snapshot_dates(
    start_date="2024-06-30",
    end_date="2026-03-31"
):
    """
    Generate monthly month-end snapshot dates.
    """

    return pd.date_range(
        start=start_date,
        end=end_date,
        freq="ME"
    )


def build_snapshot_dataset(data=None):
    """
    Generate customer-level monthly snapshot features and churn labels.

    Only customers with at least one purchase in the preceding
    365 days are included.

    Features use data available on or before the snapshot date.
    Labels use purchases in the following 90 days.
    """

    if data is None:
        data = load_source_data()

    customers = data["customers"]
    transactions = data["transactions"]
    emails = data["emails"]
    sessions = data["sessions"]
    loyalty = data["loyalty"]

    # Group source data by customer to avoid repeatedly
    # filtering the entire dataset for every snapshot.
    transaction_groups = {
        customer_id: group
        for customer_id, group in transactions.groupby("customer_id")
    }

    email_groups = {
        customer_id: group
        for customer_id, group in emails.groupby("customer_id")
    }

    session_groups = {
        customer_id: group
        for customer_id, group in sessions.groupby("customer_id")
    }

    loyalty_groups = {
        customer_id: group
        for customer_id, group in loyalty.groupby("customer_id")
    }

    snapshot_dates = generate_snapshot_dates()

    rows = []

    for snapshot_date in snapshot_dates:

        print(
            f"Building snapshot: "
            f"{snapshot_date.date()}"
        )

        for customer_id in customers["customer_id"]:

            customer_transactions = transaction_groups.get(
                customer_id,
                transactions.iloc[0:0]
            )

            # Historical purchase window.
            historical_start = (
                snapshot_date - pd.Timedelta(days=ACTIVE_DAYS)
            )

            historical_transactions = customer_transactions[
                (customer_transactions["purchase_date"] > historical_start)
                & (customer_transactions["purchase_date"] <= snapshot_date)
            ]

            # Only active customers are included.
            if historical_transactions.empty:
                continue

            customer_emails = email_groups.get(
                customer_id,
                emails.iloc[0:0]
            )

            customer_sessions = session_groups.get(
                customer_id,
                sessions.iloc[0:0]
            )

            customer_loyalty = loyalty_groups.get(
                customer_id,
                loyalty.iloc[0:0]
            )

            # Calculate features using information available
            # on or before the snapshot date.
            feature = calculate_customer_features(
                customer_id=customer_id,
                snapshot_date=snapshot_date,
                transactions=customer_transactions,
                emails=customer_emails,
                sessions=customer_sessions,
                loyalty=customer_loyalty
            )

            # Calculate label using future purchase information.
            purchase_dates = customer_transactions[
                "purchase_date"
            ].tolist()

            label = calculate_churn_label(
                purchase_dates=purchase_dates,
                snapshot_date=snapshot_date
            )

            row = vars(feature).copy()
            row["label_churn"] = int(label)

            rows.append(row)

    dataset = pd.DataFrame(rows)

    if dataset.empty:
        raise ValueError(
            "Snapshot dataset is empty. "
            "Check the source data and snapshot dates."
        )

    # Ensure consistent chronological ordering.
    dataset = dataset.sort_values(
        ["snapshot_date", "customer_id"]
    ).reset_index(drop=True)

    return dataset
