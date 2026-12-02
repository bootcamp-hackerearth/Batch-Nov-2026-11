
import pandas as pd


def calculate_customer_features(
    transactions: pd.DataFrame,
    snapshot_date: str,
    email_events: pd.DataFrame = None,
    app_sessions: pd.DataFrame = None,
    loyalty_history: pd.DataFrame = None
) -> pd.DataFrame:

    # 1. Validate transaction columns
    required_columns = {
        "customer_id",
        "purchase_date",
        "amount",
        "category",
        "discount_used"
    }

    missing_columns = required_columns - set(transactions.columns)

    if missing_columns:
        raise ValueError(
            f"Missing transaction columns: {missing_columns}"
        )

    # 2. Work with copies
    transactions = transactions.copy()
    snapshot = pd.Timestamp(snapshot_date)

    # 3. Convert transaction dates and amounts
    transactions["purchase_date"] = pd.to_datetime(
        transactions["purchase_date"],
        errors="coerce"
    )

    transactions["amount"] = pd.to_numeric(
        transactions["amount"],
        errors="coerce"
    )

    # 4. Remove invalid transaction records
    transactions = transactions.dropna(
        subset=["customer_id", "purchase_date", "amount"]
    )

    # 5. Exclude future transactions
    transactions = transactions[
        transactions["purchase_date"] <= snapshot
    ]

    # 6. Define historical windows
    start_365 = snapshot - pd.Timedelta(days=365)
    start_90 = snapshot - pd.Timedelta(days=90)
    start_30 = snapshot - pd.Timedelta(days=30)

    # 7. Filter transaction history
    purchases_365 = transactions[
        transactions["purchase_date"] > start_365
    ]

    purchases_90 = purchases_365[
        purchases_365["purchase_date"] > start_90
    ]

    results = []

    # 8. Prepare optional email dataset
    if email_events is not None:
        email_events = email_events.copy()

        required_email = {
            "customer_id", "event_date", "opened"
        }

        if not required_email.issubset(email_events.columns):
            raise ValueError("Email dataset is missing required columns.")

        email_events["event_date"] = pd.to_datetime(
            email_events["event_date"],
            errors="coerce"
        )

        email_events = email_events[
            (email_events["event_date"] > start_90) &
            (email_events["event_date"] <= snapshot)
        ]

    # 9. Prepare optional app dataset
    if app_sessions is not None:
        app_sessions = app_sessions.copy()

        required_app = {"customer_id", "session_date"}

        if not required_app.issubset(app_sessions.columns):
            raise ValueError("App dataset is missing required columns.")

        app_sessions["session_date"] = pd.to_datetime(
            app_sessions["session_date"],
            errors="coerce"
        )

        app_sessions = app_sessions[
            (app_sessions["session_date"] > start_30) &
            (app_sessions["session_date"] <= snapshot)
        ]

    # 10. Prepare optional loyalty dataset
    if loyalty_history is not None:
        loyalty_history = loyalty_history.copy()

        required_loyalty = {
            "customer_id", "recorded_at",
            "loyalty_points_balance"
        }

        if not required_loyalty.issubset(loyalty_history.columns):
            raise ValueError("Loyalty dataset is missing required columns.")

        loyalty_history["recorded_at"] = pd.to_datetime(
            loyalty_history["recorded_at"],
            errors="coerce"
        )

        loyalty_history = loyalty_history[
            loyalty_history["recorded_at"] <= snapshot
        ]

    # 11. Calculate features customer by customer
    for customer_id, customer_data in purchases_365.groupby(
        "customer_id"
    ):

        customer_data = customer_data.sort_values("purchase_date")

        # Feature 1: Recency
        last_purchase = customer_data["purchase_date"].max()

        recency_days = (
            snapshot - last_purchase
        ).days

        # Feature 2: Frequency
        frequency_365d = len(customer_data)

        # Feature 3: Monetary value
        monetary_365d = customer_data["amount"].sum()

        # Feature 4: Average basket value
        avg_basket_365d = customer_data["amount"].mean()

        # Feature 5: Days between last two actual purchases
        purchase_dates = customer_data[
            "purchase_date"
        ].sort_values()

        if len(purchase_dates) >= 2:
            days_between = (
                purchase_dates.iloc[-1] -
                purchase_dates.iloc[-2]
            ).days
        else:
            days_between = None

        # Feature 6: Discount order share in last 90 days
        customer_90 = purchases_90[
            purchases_90["customer_id"] == customer_id
        ]

        share_discount = (
            customer_90["discount_used"]
            .fillna(False)
            .astype(bool)
            .mean()
            if not customer_90.empty else 0
        )

        # Feature 7: Unique categories purchased
        categories_bought = customer_data[
            "category"
        ].nunique()

        # Feature 8: Email open rate in last 90 days
        email_open_rate = 0

        if email_events is not None:
            emails = email_events[
                email_events["customer_id"] == customer_id
            ]

            if not emails.empty:
                email_open_rate = (
                    emails["opened"]
                    .fillna(False)
                    .astype(bool)
                    .mean()
                )

        # Feature 9: App sessions in last 30 days
        app_sessions_30d = 0

        if app_sessions is not None:
            sessions = app_sessions[
                app_sessions["customer_id"] == customer_id
            ]

            app_sessions_30d = len(sessions)

        # Feature 10: Latest loyalty points balance
        loyalty_points_balance = 0

        if loyalty_history is not None:
            loyalty = loyalty_history[
                loyalty_history["customer_id"] == customer_id
            ]

            if not loyalty.empty:
                latest = loyalty.sort_values(
                    "recorded_at"
                ).iloc[-1]

                loyalty_points_balance = latest[
                    "loyalty_points_balance"
                ]

        # Store customer features
        results.append({
            "customer_id": customer_id,
            "recency_days": recency_days,
            "frequency_365d": frequency_365d,
            "monetary_365d": monetary_365d,
            "avg_basket_365d": avg_basket_365d,
            "days_between_last_two_purchases": days_between,
            "share_discount_orders_90d": share_discount,
            "categories_bought_365d": categories_bought,
            "email_open_rate_90d": email_open_rate,
            "app_sessions_30d": app_sessions_30d,
            "loyalty_points_balance": loyalty_points_balance
        })

    return pd.DataFrame(results)
