
import pandas as pd
from sqlalchemy import select

from churn.extensions import db
from churn.models.snapshot_feature import SnapshotFeatureModel


def load_snapshot_data(train_end):
    """
    Load persisted snapshot records up to train_end.
    """

    stmt = (
        select(SnapshotFeatureModel)
        .where(
            SnapshotFeatureModel.snapshot_date <= train_end
        )
        .order_by(
            SnapshotFeatureModel.snapshot_date,
            SnapshotFeatureModel.customer_id
        )
    )

    records = db.session.execute(stmt).scalars().all()

    if not records:
        raise ValueError(
            "No snapshot records found for the given train_end."
        )

    data = [
        {
            "customer_id": record.customer_id,
            "snapshot_date": record.snapshot_date,
            "recency_days": record.recency_days,
            "frequency_365d": record.frequency_365d,
            "monetary_365d": record.monetary_365d,
            "avg_basket_365d": record.avg_basket_365d,
            "days_between_last_two_purchases":
                record.days_between_last_two_purchases,
            "share_discount_orders_90d":
                record.share_discount_orders_90d,
            "categories_bought_365d":
                record.categories_bought_365d,
            "email_open_rate_90d":
                record.email_open_rate_90d,
            "app_sessions_30d": record.app_sessions_30d,
            "loyalty_points_balance":
                record.loyalty_points_balance,
            "label_churn": record.label_churn
        }
        for record in records
    ]

    df = pd.DataFrame(data)

    if df["label_churn"].isnull().any():
        raise ValueError(
            "Snapshot dataset contains missing churn labels."
        )

    df["label_churn"] = df["label_churn"].astype(int)

    return df
