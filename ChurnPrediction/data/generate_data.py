from pathlib import Path
import random
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = DATA_DIR / "customer_data.csv"

random.seed(42)

def generate_customer_data():
    records = []

    value_bands = ["Bronze", "Silver", "Gold", "Platinum"]

    for customer_id in range(1, 21):
        for snapshot_date in pd.date_range(
            "2025-01-01", "2025-03-01", freq="MS"
        ):
            frequency = random.randint(1, 15)
            monetary = round(random.uniform(1000, 30000), 2)
            recency = random.randint(1, 150)

            records.append({
                "customer_id": f"CUST{customer_id:04d}",
                "snapshot_date": snapshot_date.date(),
                "recency_days": recency,
                "frequency_365d": frequency,
                "monetary_365d": monetary,
                "avg_basket_365d": round(monetary / frequency, 2),
                "days_between_last_two_purchases": (
                    random.randint(1, 180) if frequency >= 2 else None
                ),
                "share_discount_orders_90d": round(
                    random.uniform(0, 1), 2
                ),
                "categories_bought_365d": random.randint(1, 8),
                "email_open_rate_90d": round(
                    random.uniform(0, 1), 2
                ),
                "app_sessions_30d": random.randint(0, 40),
                "loyalty_points_balance": random.randint(0, 5000),
                "label_churn": int(
                    recency > 90 and frequency >= 1
                ),
                "customer_value_band": random.choice(value_bands),
                "twelve_month_spend": round(
                    monetary * random.uniform(1, 2), 2
                )
            })

    dataset = pd.DataFrame(records)
    dataset.to_csv(OUTPUT_FILE, index=False)

    print("Customer dataset generated successfully!")
    print("Total records:", len(dataset))
    print("Total customers:", dataset["customer_id"].nunique())
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    generate_customer_data()