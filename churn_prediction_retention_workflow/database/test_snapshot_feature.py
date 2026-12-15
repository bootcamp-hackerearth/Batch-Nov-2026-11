
from datetime import date
from database.connection import SessionLocal
from database.snapshot_feature_model import SnapshotFeatureModel

session = SessionLocal()

try:
    record = SnapshotFeatureModel(
        customer_id="TEST001",
        snapshot_date=date(2026, 12, 14),
        recency_days=15,
        frequency_365d=12,
        monetary_365d=5000.00,
        avg_basket_365d=416.67,
        share_discount_orders_90d=0.2500,
        email_open_rate_90d=0.7500,
        app_sessions_30d=20,
        loyalty_points_balance=1500,
        label_churn=False
    )

    session.add(record)
    session.commit()

    result = session.query(SnapshotFeatureModel).filter_by(
        customer_id="TEST001"
    ).first()

    print("Record inserted successfully!")
    print("Customer ID:", result.customer_id)
    print("Snapshot Date:", result.snapshot_date)
    print("Churn Label:", result.label_churn)

except Exception as error:
    session.rollback()
    print("Error:", error)

finally:
    session.close()
