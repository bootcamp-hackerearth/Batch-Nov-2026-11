from datetime import timedelta


class SnapshotFeature:
    def __init__(
        self,
        customer_id,
        snapshot_date,
        recency_days,
        frequency_365d,
        monetary_365d,
        avg_basket_365d,
        days_between_last_two_purchases,
        share_discount_orders_90d,
        categories_bought_365d,
        email_open_rate_90d,
        app_sessions_30d,
        loyalty_points_balance,
        label_churn=None
    ):
        self.customer_id = customer_id
        self.snapshot_date = snapshot_date
        self.recency_days = recency_days
        self.frequency_365d = frequency_365d
        self.monetary_365d = monetary_365d
        self.avg_basket_365d = avg_basket_365d
        self.days_between_last_two_purchases = days_between_last_two_purchases
        self.share_discount_orders_90d = share_discount_orders_90d
        self.categories_bought_365d = categories_bought_365d
        self.email_open_rate_90d = email_open_rate_90d
        self.app_sessions_30d = app_sessions_30d
        self.loyalty_points_balance = loyalty_points_balance
        self.label_churn = label_churn


def calculate_customer_features(
    customer_id,
    snapshot_date,
    transactions,
    emails,
    sessions,
    loyalty
):
    start_365d = snapshot_date - timedelta(days=365)

    customer_transactions = transactions[
        (transactions["customer_id"] == customer_id)
        & (transactions["purchase_date"] > start_365d)
        & (transactions["purchase_date"] <= snapshot_date)
    ]

    purchase_dates = sorted(customer_transactions["purchase_date"])

    frequency_365d = len(customer_transactions)
    monetary_365d = customer_transactions["amount"].sum()

    avg_basket_365d = (
        monetary_365d / frequency_365d
        if frequency_365d > 0
        else 0
    )

    recency_days = (
        (snapshot_date - purchase_dates[-1]).days
        if purchase_dates
        else None
    )

    all_customer_transactions = transactions[
        (transactions["customer_id"] == customer_id)
        & (transactions["purchase_date"] <= snapshot_date)
    ]

    all_purchase_dates = sorted(
        all_customer_transactions["purchase_date"]
    )

    days_between_last_two_purchases = (
        (all_purchase_dates[-1] - all_purchase_dates[-2]).days
        if len(all_purchase_dates) >= 2
        else None
    )

    start_90d = snapshot_date - timedelta(days=90)

    recent_transactions = transactions[
        (transactions["customer_id"] == customer_id)
        & (transactions["purchase_date"] > start_90d)
        & (transactions["purchase_date"] <= snapshot_date)
    ]

    share_discount_orders_90d = (
        recent_transactions["discount_used"].sum()
        / len(recent_transactions)
        if len(recent_transactions) > 0
        else 0
    )

    categories_bought_365d = customer_transactions["category"].nunique()

    recent_emails = emails[
        (emails["customer_id"] == customer_id)
        & (emails["event_date"] > start_90d)
        & (emails["event_date"] <= snapshot_date)
    ]

    email_open_rate_90d = (
        recent_emails["opened"].sum() / len(recent_emails)
        if len(recent_emails) > 0
        else 0
    )

    start_30d = snapshot_date - timedelta(days=30)

    recent_sessions = sessions[
        (sessions["customer_id"] == customer_id)
        & (sessions["session_date"] >= start_30d)
        & (sessions["session_date"] <= snapshot_date)
    ]


    if "sessions" in recent_sessions.columns:
        app_sessions_30d = recent_sessions["sessions"].sum()
    else:
        app_sessions_30d = len(recent_sessions)


    customer_loyalty = loyalty[
        (loyalty["customer_id"] == customer_id)
        & (loyalty["record_date"] <= snapshot_date)
    ].sort_values("record_date")

    loyalty_points_balance = (
        customer_loyalty.iloc[-1]["points_balance"]
        if not customer_loyalty.empty
        else None
    )

    return SnapshotFeature(
        customer_id=customer_id,
        snapshot_date=snapshot_date,
        recency_days=recency_days,
        frequency_365d=frequency_365d,
        monetary_365d=monetary_365d,
        avg_basket_365d=avg_basket_365d,
        days_between_last_two_purchases=days_between_last_two_purchases,
        share_discount_orders_90d=share_discount_orders_90d,
        categories_bought_365d=categories_bought_365d,
        email_open_rate_90d=email_open_rate_90d,
        app_sessions_30d=app_sessions_30d,
        loyalty_points_balance=loyalty_points_balance
    )