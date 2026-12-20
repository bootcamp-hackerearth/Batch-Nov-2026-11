from churn.extensions import db


class OfferCostModel(db.Model):
    __tablename__ = "offer_cost"

    offer_code = db.Column(
        db.String(64),
        primary_key=True
    )

    estimated_cost = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    is_sample = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )