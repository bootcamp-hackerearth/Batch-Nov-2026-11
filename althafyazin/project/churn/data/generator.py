
import numpy as np
import pandas as pd

from churn.config import RANDOM_SEED


def generate_sample_data(
    n_customers=20_000,
    start_date="2023-01-01",
    months=36,
    seed=RANDOM_SEED,
):
    rng = np.random.default_rng(seed)

    start = pd.Timestamp(start_date)
    end = start + pd.DateOffset(months=months)

    customer_ids = [
        f"C{i:05d}" for i in range(1, n_customers + 1)
    ]

    churn_customers = set(
        rng.choice(
            customer_ids,
            size=int(n_customers * 0.20),
            replace=False,
        )
    )

    # 1. Transactions
    transactions = []

    for customer_id in customer_ids:
        is_churn_customer = customer_id in churn_customers

        monthly_rate = rng.integers(2, 6)

        for month in range(months):
            # Reduce purchase frequency for selected customers
            # beginning at month 24.
            if is_churn_customer and month >= 24:
                purchase_count = 0 if month >= 27 else rng.integers(0, 2)
            else:
                purchase_count = monthly_rate

            month_start = start + pd.DateOffset(months=month)
            month_end = month_start + pd.DateOffset(months=1)

            for _ in range(purchase_count):
                purchase_date = month_start + pd.Timedelta(
                    days=int(
                        rng.integers(
                            0,
                            max(1, (month_end - month_start).days),
                        )
                    )
                )

                transactions.append({
                    "customer_id": customer_id,
                    "purchase_date": purchase_date,
                    "amount": round(
                        float(rng.uniform(200, 5000)), 2
                    ),
                    "discount_used": int(rng.random() < 0.30),
                    "category": rng.choice([
                        "Electronics",
                        "Fashion",
                        "Grocery",
                        "Home",
                        "Beauty",
                    ]),
                })

    transactions = pd.DataFrame(transactions)

    # 2. Email activity
    email_rows = []

    for customer_id in customer_ids:
        for month in range(months):
            month_start = start + pd.DateOffset(months=month)

            for _ in range(2):
                email_rows.append({
                    "customer_id": customer_id,
                    "event_date": month_start + pd.Timedelta(
                        days=int(rng.integers(0, 28))
                    ),
                    "opened": int(rng.random() < 0.45),
                })

    emails = pd.DataFrame(email_rows)

    # 3. App sessions
    session_rows = []

    for customer_id in customer_ids:
        for month in range(months):
            month_start = start + pd.DateOffset(months=month)
            session_count = int(rng.integers(1, 9))

            for _ in range(session_count):
                session_rows.append({
                    "customer_id": customer_id,
                    "session_date": month_start + pd.Timedelta(
                        days=int(rng.integers(0, 28))
                    ),
                })

    sessions = pd.DataFrame(session_rows)

    # 4. Loyalty balances
    loyalty_rows = []

    for customer_id in customer_ids:
        points = int(rng.integers(0, 1000))

        for month in range(months):
            month_start = start + pd.DateOffset(months=month)

            points = max(
                0,
                points + int(rng.integers(-50, 100))
            )

            loyalty_rows.append({
                "customer_id": customer_id,
                "record_date": month_start,
                "points_balance": points,
            })

    loyalty = pd.DataFrame(loyalty_rows)

    return {
        "transactions": transactions,
        "emails": emails,
        "sessions": sessions,
        "loyalty": loyalty,
    }
