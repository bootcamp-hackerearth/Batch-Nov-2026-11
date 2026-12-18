
from churn.extensions import db


class CustomerProfileModel(db.Model):

    __tablename__ = "customer_profile"

    customer_id = db.Column(
        db.String(64),
        primary_key=True
    )

    value_band = db.Column(
        db.String(20),
        nullable=False
    )

    opted_out = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )
