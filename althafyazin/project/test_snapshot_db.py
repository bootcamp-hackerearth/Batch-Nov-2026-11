
from datetime import date
from decimal import Decimal

from churn.create_tables import app
from churn.extensions import db
from churn.models.snapshot_feature import SnapshotFeatureModel


with app.app_context():

    customer = SnapshotFeatureModel(
        customer_id="C001",
        snapshot_date=date(2026, 12, 17),
        recency_days=15,
        frequency_365d=12,
        monetary_365d=Decimal("15000.00"),
        avg_basket_365d=Decimal("1250.00"),
        share_discount_orders_90d=Decimal("0.2500"),
        email_open_rate_90d=Decimal("0.7500"),
        app_sessions_30d=20,
        loyalty_points_balance=500,
        label_churn=False
    )

    # Insert
    db.session.add(customer)
    db.session.commit()

    print("Customer inserted successfully!")

    # Retrieve
    result = db.session.get(
        SnapshotFeatureModel,
        ("C001", date(2026, 12, 17))
    )

    print("Retrieved customer:", result.customer_id)
    print("Recency:", result.recency_days)
    print("Frequency:", result.frequency_365d)

    # Clean up test record
    db.session.delete(result)
    db.session.commit()

    print("Test record deleted successfully!")
