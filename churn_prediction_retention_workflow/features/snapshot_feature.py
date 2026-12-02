
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional


@dataclass
class SnapshotFeature:
    customer_id: str
    snapshot_date: date
    recency_days: int
    frequency_365d: int
    monetary_365d: Decimal
    avg_basket_365d: Decimal
    share_discount_orders_90d: Decimal
    email_open_rate_90d: Decimal
    app_sessions_30d: int
    loyalty_points_balance: int
    label_churn: Optional[bool] = None
