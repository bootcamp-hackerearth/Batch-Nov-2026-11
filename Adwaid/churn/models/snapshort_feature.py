from dataclasses import dataclass

@dataclass
class SnapshortFeature:
    customer_id: str
    snapshot_date: str
    recency_days: int
    frequency_365d: int
    monetary_365d: float
    avg_basket_365d: float
    share_discount_orders_90d: float
    email_open_rate_90d: float
    app_session_30d: int
    loyalty_points_balance: int=0
    label_churn: int=0


if __name__ == "__main__":
    sample= SnapshortFeature(
        customer_id="C001",
        snapshot_date="2026-11-01",
        recency_days=30,
        frequency_365d=5,
        monetary_365d=4500.0,
        avg_basket_365d=900.0,
        share_discount_orders_90d=0.2,
        email_open_rate_90d=0.5,
        app_session_30d=12,
        loyalty_points_balance=100,
        label_churn=0
    )
    print(sample)