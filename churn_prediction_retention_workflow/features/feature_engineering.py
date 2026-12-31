
import pandas as pd


def calculate_customer_features(
    transactions: pd.DataFrame,
    snapshot_date: str,
    email_events: pd.DataFrame = None,
    app_sessions: pd.DataFrame = None,
    loyalty_history: pd.DataFrame = None
) -> pd.DataFrame:

    snapshot = pd.Timestamp(snapshot_date)

    required = {
        "customer_id", "purchase_date", "amount",
        "category", "discount_used"
    }

    if not required.issubset(transactions.columns):
        raise ValueError(
            f"Missing transaction columns: {required - set(transactions.columns)}"
        )

    transactions = transactions.copy()

    transactions["purchase_date"] = pd.to_datetime(
        transactions["purchase_date"], errors="coerce"
    )

    transactions["amount"] = pd.to_numeric(
        transactions["amount"], errors="coerce"
    )

    transactions = transactions.dropna(
        subset=["customer_id", "purchase_date", "amount"]
    )

    transactions = transactions[
        transactions["purchase_date"] <= snapshot
    ]

    start_365 = snapshot - pd.Timedelta(days=365)
    start_90 = snapshot - pd.Timedelta(days=90)
    start_30 = snapshot - pd.Timedelta(days=30)

    purchases_365 = transactions[
        transactions["purchase_date"] > start_365
    ].copy()

    purchases_90 = purchases_365[
        purchases_365["purchase_date"] > start_90
    ]

    # Convert boolean-like values safely.
    def to_boolean(series):
        return (
            series.astype(str).str.strip().str.lower()
            .map({
                "true": True,
                "1": True,
                "yes": True,
                "false": False,
                "0": False,
                "no": False
            })
            .fillna(False)
        )

    # Email engagement features.
    if email_events is not None:
        email_events = email_events.copy()

        required_email = {
            "customer_id", "event_date", "opened"
        }

        if not required_email.issubset(email_events.columns):
            raise ValueError(
                "Email dataset is missing required columns."
            )

        email_events["event_date"] = pd.to_datetime(
            email_events["event_date"], errors="coerce"
        )

        email_events = email_events.dropna(
            subset=["customer_id", "event_date"]
        )

        email_events = email_events[
            (email_events["event_date"] > start_90) &
            (email_events["event_date"] <= snapshot)
        ]

        email_events["opened"] = to_boolean(
            email_events["opened"]
        )

    # App activity features.
    if app_sessions is not None:
        app_sessions = app_sessions.copy()

        required_app = {
            "customer_id", "session_date", "sessions"
        }

        if not required_app.issubset(app_sessions.columns):
            raise ValueError(
                "App dataset is missing required columns."
            )

        app_sessions["session_date"] = pd.to_datetime(
            app_sessions["session_date"], errors="coerce"
        )

        app_sessions["sessions"] = pd.to_numeric(
            app_sessions["sessions"], errors="coerce"
        )

        app_sessions = app_sessions.dropna(
            subset=["customer_id", "session_date", "sessions"]
        )

        app_sessions = app_sessions[
            (app_sessions["session_date"] > start_30) &
            (app_sessions["session_date"] <= snapshot)
        ]

    # Loyalty history features.
    if loyalty_history is not None:
        loyalty_history = loyalty_history.copy()

        required_loyalty = {
            "customer_id",
            "recorded_at",
            "loyalty_points_balance"
        }

        if not required_loyalty.issubset(loyalty_history.columns):
            raise ValueError(
                "Loyalty dataset is missing required columns."
            )

        loyalty_history["recorded_at"] = pd.to_datetime(
            loyalty_history["recorded_at"], errors="coerce"
        )

        loyalty_history = loyalty_history.dropna(
            subset=[
                "customer_id",
                "recorded_at",
                "loyalty_points_balance"
            ]
        )

        loyalty_history = loyalty_history[
            loyalty_history["recorded_at"] <= snapshot
        ]

    results = []

    for customer_id, customer_data in purchases_365.groupby(
        "customer_id"
    ):

        customer_data = customer_data.sort_values(
            "purchase_date"
        )

        purchase_dates = customer_data["purchase_date"]

        recency_days = (
            snapshot - purchase_dates.max()
        ).days

        frequency_365d = len(customer_data)

        monetary_365d = customer_data["amount"].sum()

        avg_basket_365d = customer_data["amount"].mean()

        # Days between the latest two purchases.
        days_between = (
            (
                purchase_dates.iloc[-1] -
                purchase_dates.iloc[-2]
            ).days
            if frequency_365d >= 2 else None
        )

        # Discount usage in the last 90 days.
        customer_90 = purchases_90[
            purchases_90["customer_id"] == customer_id
        ]

        share_discount = (
            to_boolean(customer_90["discount_used"]).mean()
            if not customer_90.empty else 0.0
        )

        # Number of unique categories purchased.
        categories_bought = customer_data[
            "category"
        ].nunique()

        # Email open rate.
        email_open_rate = 0.0

        if email_events is not None:
            emails = email_events[
                email_events["customer_id"] == customer_id
            ]

            if not emails.empty:
                email_open_rate = emails["opened"].mean()

        # Sum actual app sessions, not activity rows.
        app_sessions_30d = 0

        if app_sessions is not None:
            customer_app = app_sessions[
                app_sessions["customer_id"] == customer_id
            ]

            if not customer_app.empty:
                app_sessions_30d = int(
                    customer_app["sessions"].sum()
                )

        # Latest available loyalty balance as of snapshot.
        loyalty_points_balance = 0

        if loyalty_history is not None:
            loyalty = loyalty_history[
                loyalty_history["customer_id"] == customer_id
            ]

            if not loyalty.empty:
                latest = loyalty.sort_values(
                    "recorded_at"
                ).iloc[-1]

                loyalty_points_balance = int(
                    latest["loyalty_points_balance"]
                )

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
