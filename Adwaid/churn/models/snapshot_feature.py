from Adwaid.churn.extensions import db


class SnapshotFeature(db.Model):
    __tablename__ = "snapshot_feature"

    customer_id = db.Column(db.String(32), primary_key=True)
    snapshot_date = db.Column(db.Date, primary_key=True)

    recency_days = db.Column(db.Integer, nullable=True)
    frequency_365d = db.Column(db.Integer, nullable=False, default=0)
    monetary_365d = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    avg_basket_365d = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    share_discount_orders_90d = db.Column(db.Numeric(5, 4), nullable=False, default=0)
    email_open_rate_90d = db.Column(db.Numeric(5, 4), nullable=False, default=0)
    app_sessions_30d = db.Column(db.Integer, nullable=False, default=0)
    loyalty_points_balance = db.Column(db.Integer, nullable=True)
    label_churn = db.Column(db.Integer, nullable=False, default=0)

    __table_args__ = (
        db.CheckConstraint("label_churn IN (0, 1)", name="ck_snapshot_label_churn"),
    )