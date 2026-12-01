
class SnapshotFeature:
    def __init__(
        self,
        customer_id,
        snapshot_date,
        recency_days,
        frequency_365d,
        monetary_365d,
        avg_basket_365d,
        share_discount_orders_90d,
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
        self.share_discount_orders_90d = share_discount_orders_90d
        self.email_open_rate_90d = email_open_rate_90d
        self.app_sessions_30d = app_sessions_30d
        self.loyalty_points_balance = loyalty_points_balance
        self.label_churn = label_churn
