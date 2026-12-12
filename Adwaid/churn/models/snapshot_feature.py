from extensions import db


class SnapshotFeature(db.Model):

    __tablename__ = "snapshot_feature"

    customer_id = db.Column(
        db.String(50),
        primary_key=True
    )

    snapshot_date = db.Column(
        db.Date,
        primary_key=True
    )

    recency_days = db.Column(
        db.Integer
    )

    frequency_365d = db.Column(
        db.Integer
    )

    monetary_365d = db.Column(
        db.Numeric(12, 2)
    )

    avg_basket_365d = db.Column(
        db.Numeric(12, 2)
    )

    share_discount_orders_90d = db.Column(
        db.Numeric(5, 4)
    )

    email_open_rate_90d = db.Column(
        db.Numeric(5, 4)
    )

    app_sessions_30d = db.Column(
        db.Integer
    )

    loyalty_points_balance = db.Column(
        db.Integer
    )

    label_churn = db.Column(
        db.Boolean
    )

    def __repr__(self):
        return f"<SnapshotFeature {self.customer_id}>"