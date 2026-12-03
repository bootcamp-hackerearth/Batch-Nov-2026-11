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

    
    def __post_init__(self) -> None:
        self.customer_id = self.customer_id.strip().upper()
        self.snapshot_date = self.snapshot_date.strip()
        if not self.customer_id:
            raise ValueError("customer_id cannot be empty.")
        if self.label_churn not in (0, 1):
            raise ValueError("label_churn must be 0 or 1.")
        if self.recency_days < 0 or self.frequency_365d < 0:
            raise ValueError("recency_days and frequency_365d must be non-negative.")

    def summary_line(self) -> str:
        return (
            f"{self.customer_id} ' '{self.snapshot_date} ' ' "
            f"Recency: {self.recency_days}d ' ' Freq: {self.frequency_365d}  ' ' "
            f"Spend: ${self.monetary_365d:,.2f} ' ' Churn: {self.label_churn}"
        )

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
    print(sample.summary_line())