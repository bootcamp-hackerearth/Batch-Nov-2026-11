
import pandas as pd

from sqlalchemy.dialects.mysql import insert

from churn.extensions import db
from churn.models.snapshot_feature import SnapshotFeatureModel


# Columns that should be stored in snapshot_feature.
SNAPSHOT_COLUMNS = [
    "customer_id",
    "snapshot_date",
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "days_between_last_two_purchases",
    "share_discount_orders_90d",
    "categories_bought_365d",
    "email_open_rate_90d",
    "app_sessions_30d",
    "loyalty_points_balance",
    "label_churn"
]


def clean_value(value):
    """
    Convert pandas and NumPy values into values
    that SQLAlchemy can store.
    """

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.date()

    if hasattr(value, "item"):
        value = value.item()

    return value


def save_snapshot_dataset(dataset):
    """
    Insert new snapshot records or update existing records.

    Composite key:
        customer_id + snapshot_date

    Returns the number of processed records.
    """

    if dataset.empty:
        raise ValueError("Snapshot dataset is empty.")

    missing_columns = [
        column
        for column in SNAPSHOT_COLUMNS
        if column not in dataset.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing snapshot columns: {missing_columns}"
        )

    records = []

    for _, row in dataset[SNAPSHOT_COLUMNS].iterrows():

        record = {
            column: clean_value(row[column])
            for column in SNAPSHOT_COLUMNS
        }

        records.append(record)

    # Update all non-primary-key columns when a
    # customer_id + snapshot_date combination exists.
    update_columns = [
        column
        for column in SNAPSHOT_COLUMNS
        if column not in ("customer_id", "snapshot_date")
    ]

    try:
        # Process in batches to avoid oversized SQL statements.
        for start in range(0, len(records), 1000):

            batch = records[start:start + 1000]

            stmt = insert(SnapshotFeatureModel).values(batch)

            stmt = stmt.on_duplicate_key_update(
                **{
                    column: getattr(stmt.inserted, column)
                    for column in update_columns
                }
            )

            db.session.execute(stmt)

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return len(records)
