from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = DATA_DIR / "transactions.csv"
ACTIVITY_OUTPUT_FILE = DATA_DIR / "customer_activity.csv"
RANDOM_SEED = 42
TOTAL_CUSTOMERS = 20_000
START_DATE = "2024-01-01"
TOTAL_MONTHS = 36
AFFECTED_CUSTOMER_PERCENT = 0.20


def generate_transactions():
    rng = np.random.default_rng(RANDOM_SEED)

    customer_ids = [
        f"CUST{i:05d}"
        for i in range(1, TOTAL_CUSTOMERS + 1)
    ]

    affected_count = int(
        TOTAL_CUSTOMERS * AFFECTED_CUSTOMER_PERCENT
    )

    affected_customers = set(
        rng.choice(
            customer_ids,
            size=affected_count,
            replace=False
        )
    )

    records = []
    transaction_id = 1

    months = pd.date_range(
        START_DATE,
        periods=TOTAL_MONTHS,
        freq="MS"
    )

    for customer_id in customer_ids:
        is_affected = customer_id in affected_customers

        for month_number, month_start in enumerate(months, start=1):
            # Normal monthly purchase frequency
            monthly_frequency = 2.5

            # Reduce frequency for 20% of customers from month 24
            if is_affected and month_number >= 24:
                monthly_frequency = 0.6

            purchase_count = rng.poisson(monthly_frequency)

            for _ in range(purchase_count):
                next_month = month_start + pd.offsets.MonthBegin(1)

                days_in_month = (next_month - month_start).days

                purchase_day = rng.integers(
                    0, days_in_month
                )

                purchase_date = (
                    month_start
                    + pd.Timedelta(days=int(purchase_day))
                )

                records.append({
                    "transaction_id": transaction_id,
                    "customer_id": customer_id,
                    "purchase_date": purchase_date.date(),
                    "amount": round(
                        float(rng.uniform(100, 5000)), 2
                    ),
                    "discount_used": int(rng.choice([0, 1])),
                    "category": rng.choice([
                        "Electronics",
                        "Fashion",
                        "Grocery",
                        "Home",
                        "Beauty"
                    ])
                })

                transaction_id += 1

    transactions = pd.DataFrame(records)

    transactions.to_csv(OUTPUT_FILE, index=False)

    print("Transaction dataset generated successfully!")
    print("Total transactions:", len(transactions))
    print("Total customers:", transactions["customer_id"].nunique())
    print("Affected customers:", affected_count)
    print("Date range:",
          transactions["purchase_date"].min(),
          "to",
          transactions["purchase_date"].max())
    print("Output:", OUTPUT_FILE)


def generate_customer_activity():
    rng = np.random.default_rng(RANDOM_SEED + 1)

    records = []

    months = pd.date_range(
        START_DATE,
        periods=TOTAL_MONTHS,
        freq="MS"
    )

    for customer_number in range(1, TOTAL_CUSTOMERS + 1):
        customer_id = f"CUST{customer_number:05d}"

        loyalty_balance = int(rng.integers(100, 5000))

        for snapshot_date in months:
            records.append({
                "customer_id": customer_id,
                "snapshot_date": snapshot_date.date(),
                "email_open_rate_90d": round(
                    float(rng.uniform(0, 1)), 4
                ),
                "app_sessions_30d": int(
                    rng.integers(0, 41)
                ),
                "loyalty_points_balance": loyalty_balance
            })

            # Simulate changes in loyalty points over time
            loyalty_balance = max(
                0,
                loyalty_balance + int(rng.integers(-100, 201))
            )

    activity_data = pd.DataFrame(records)

    activity_data.to_csv(
        ACTIVITY_OUTPUT_FILE,
        index=False
    )

    print("\nCustomer activity data generated!")
    print("Total records:", len(activity_data))
    print("Total customers:", activity_data["customer_id"].nunique())
    print("Output:", ACTIVITY_OUTPUT_FILE)

if __name__ == "__main__":
    generate_transactions()
    generate_customer_activity()