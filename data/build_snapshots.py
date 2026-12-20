
from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent

TRANSACTIONS_FILE = DATA_DIR / "transactions.csv"
ACTIVITY_FILE = DATA_DIR / "customer_activity.csv"
OUTPUT_FILE = DATA_DIR / "snapshot_features.csv"

ACTIVE_DAYS = 365
CHURN_DAYS = 90


def build_snapshots():
    print("Loading datasets...", flush=True)

    transactions = pd.read_csv(
        TRANSACTIONS_FILE,
        parse_dates=["purchase_date"]
    )

    activity = pd.read_csv(
        ACTIVITY_FILE,
        parse_dates=["snapshot_date"]
    )

    transactions = transactions.sort_values(
        ["customer_id", "purchase_date"]
    )

    # Prepare activity lookup
    activity_lookup = activity.set_index(
        ["customer_id", "snapshot_date"]
    )

    snapshots = pd.date_range(
        "2025-01-01",
        "2026-10-01",
        freq="MS"
    )

    records = []

    print("Building monthly snapshots...", flush=True)

    grouped_transactions = transactions.groupby("customer_id")

    total_customers = transactions["customer_id"].nunique()

    for customer_number, (customer_id, customer_data) in enumerate(
        grouped_transactions,
        start=1
    ):
        dates = customer_data["purchase_date"].to_numpy(
            dtype="datetime64[ns]"
        )

        amounts = customer_data["amount"].to_numpy(dtype=float)
        discounts = customer_data["discount_used"].to_numpy(dtype=int)
        categories = customer_data["category"].to_numpy()

        for snapshot_date in snapshots:

            snapshot = np.datetime64(snapshot_date)

            # Previous 365 days, including snapshot date
            lookback_start = snapshot - np.timedelta64(
                ACTIVE_DAYS, "D"
            )

            start_index = np.searchsorted(
                dates, lookback_start, side="right"
            )

            end_index = np.searchsorted(
                dates, snapshot, side="right"
            )

            if start_index == end_index:
                continue

            # Previous 365-day transactions
            previous_amounts = amounts[start_index:end_index]
            previous_discounts = discounts[start_index:end_index]
            previous_categories = categories[start_index:end_index]
            previous_dates = dates[start_index:end_index]

            frequency = len(previous_amounts)

            recency_days = int(
                (snapshot - previous_dates[-1])
                / np.timedelta64(1, "D")
            )

            monetary = float(previous_amounts.sum())
            avg_basket = float(previous_amounts.mean())

            if frequency >= 2:
                days_between = int(
                    (previous_dates[-1] - previous_dates[-2])
                    / np.timedelta64(1, "D")
                )
            else:
                days_between = None

            categories_count = len(
                np.unique(previous_categories)
            )

            # Previous 90 days for discount share
            recent_start = snapshot - np.timedelta64(90, "D")

            recent_index = np.searchsorted(
                dates, recent_start, side="right"
            )

            recent_discounts = discounts[
                recent_index:end_index
            ]

            discount_share = (
                float(recent_discounts.mean())
                if len(recent_discounts) > 0
                else 0.0
            )

            # Activity values recorded at snapshot date
            activity_key = (
                customer_id,
                snapshot_date
            )

            if activity_key not in activity_lookup.index:
                continue

            customer_activity = activity_lookup.loc[activity_key]

            # Following 90 days are used ONLY for the label
            future_end = snapshot + np.timedelta64(
                CHURN_DAYS, "D"
            )

            future_start_index = np.searchsorted(
                dates, snapshot, side="right"
            )

            future_end_index = np.searchsorted(
                dates, future_end, side="right"
            )

            future_frequency = (
                future_end_index - future_start_index
            )

            label_churn = int(future_frequency == 0)

            records.append({
                "customer_id": customer_id,
                "snapshot_date": snapshot_date.date(),
                "recency_days": recency_days,
                "frequency_365d": frequency,
                "monetary_365d": round(monetary, 2),
                "avg_basket_365d": round(avg_basket, 2),
                "days_between_last_two_purchases": days_between,
                "share_discount_orders_90d": round(
                    discount_share, 4
                ),
                "categories_bought_365d": categories_count,
                "email_open_rate_90d": customer_activity[
                    "email_open_rate_90d"
                ],
                "app_sessions_30d": customer_activity[
                    "app_sessions_30d"
                ],
                "loyalty_points_balance": customer_activity[
                    "loyalty_points_balance"
                ],
                "label_churn": label_churn
            })

        if customer_number % 2000 == 0:
            print(
                f"Processed {customer_number}/{total_customers} customers",
                flush=True
            )

    result = pd.DataFrame(records)

    result.to_csv(OUTPUT_FILE, index=False)

    print("\nSnapshot dataset generated successfully!")
    print("Total records:", len(result))
    print("Total customers:", result["customer_id"].nunique())
    print(
        "Churn rate:",
        round(result["label_churn"].mean() * 100, 2),
        "%"
    )
    print(
        "Date range:",
        result["snapshot_date"].min(),
        "to",
        result["snapshot_date"].max()
    )
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    build_snapshots()