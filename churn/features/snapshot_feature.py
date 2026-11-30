"""Data model for the snapshot_feature table (RET-CP-05)."""

from dataclasses import dataclass


@dataclass
class SnapshotFeature:
    customer_id: str
    snapshot_date: str
    recency_days: int
    frequency_365d: int
    monetary_365d: float
    avg_basket_365d: float
    share_discount_orders_90d: float
    email_open_rate_90d: float
    app_sessions_30d: int
    loyalty_points_balance: int
    label_churn: int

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
            f"{self.customer_id} | {self.snapshot_date} | "
            f"Recency: {self.recency_days}d | Freq: {self.frequency_365d} | "
            f"Spend: ${self.monetary_365d:,.2f} | Churn: {self.label_churn}"
        )


if __name__ == "__main__":
    sample = SnapshotFeature(
        customer_id="  cust-1042 ",
        snapshot_date="2026-11-30",
        recency_days=68,
        frequency_365d=5,
        monetary_365d=640.50,
        avg_basket_365d=128.10,
        share_discount_orders_90d=0.40,
        email_open_rate_90d=0.12,
        app_sessions_30d=1,
        loyalty_points_balance=320,
        label_churn=1,
    )
    print(sample)
    print(sample.summary_line())
