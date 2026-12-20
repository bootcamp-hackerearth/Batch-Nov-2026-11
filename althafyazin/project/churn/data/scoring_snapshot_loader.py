
from sqlalchemy import func, select

from churn.config import ACTIVE_DAYS
from churn.extensions import db
from churn.models.snapshot_feature import SnapshotFeatureModel


def load_latest_customer_snapshots():
    """
    Load the latest feature snapshot for each active customer.

    Unlike the training loader, this function does not require
    label_churn because scoring does not need actual churn labels.
    """

    # Find the latest snapshot date for each customer.
    latest_dates = (
        select(
            SnapshotFeatureModel.customer_id,
            func.max(
                SnapshotFeatureModel.snapshot_date
            ).label("latest_snapshot_date")
        )
        .group_by(
            SnapshotFeatureModel.customer_id
        )
        .subquery()
    )

    # Retrieve the complete snapshot records.
    stmt = (
        select(SnapshotFeatureModel)
        .join(
            latest_dates,
            (
                SnapshotFeatureModel.customer_id
                == latest_dates.c.customer_id
            )
            &
            (
                SnapshotFeatureModel.snapshot_date
                == latest_dates.c.latest_snapshot_date
            )
        )
        .where(
            SnapshotFeatureModel.recency_days.isnot(None),
            SnapshotFeatureModel.recency_days <= ACTIVE_DAYS
        )
        .order_by(
            SnapshotFeatureModel.customer_id
        )
    )

    records = db.session.execute(
        stmt
    ).scalars().all()

    customers = []

    for record in records:

        customers.append({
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
            "app_sessions_30d":
                record.app_sessions_30d
        })

    return customers
