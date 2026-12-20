
from churn.extensions import db


class SnapshotFeatureModel(db.Model):

    __tablename__ = "snapshot_feature"

    # Composite Primary Key
    customer_id = db.Column(
        db.String(64),
        primary_key=True
    )

    snapshot_date = db.Column(
        db.Date,
        primary_key=True
    )

    # Customer features
    recency_days = db.Column(db.Integer)

    frequency_365d = db.Column(db.Integer)

    monetary_365d = db.Column(db.Numeric(12, 2))

    avg_basket_365d = db.Column(db.Numeric(12, 2))

    days_between_last_two_purchases = db.Column(db.Integer)

    share_discount_orders_90d = db.Column(db.Numeric(5, 4))

    categories_bought_365d = db.Column(db.Integer)

    email_open_rate_90d = db.Column(db.Numeric(5, 4))

    app_sessions_30d = db.Column(db.Integer)

    loyalty_points_balance = db.Column(db.Integer)

    # Churn label
    label_churn = db.Column(
        db.Boolean,
        nullable=True
    )
