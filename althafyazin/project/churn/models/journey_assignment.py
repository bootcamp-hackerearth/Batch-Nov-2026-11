
from churn.extensions import db


class JourneyAssignmentModel(db.Model):

    __tablename__ = "journey_assignment"

    campaign_id = db.Column(
        db.String(64),
        primary_key=True
    )

    customer_id = db.Column(
        db.String(64),
        primary_key=True
    )

    assignment_group = db.Column(
        "group",
        db.Text,
        nullable=False
    )

    offer_code = db.Column(
        db.Text,
        nullable=True
    )

    entered_at = db.Column(
        db.Date,
        nullable=False
    )

    retained_90d = db.Column(
        db.Boolean,
        nullable=True
    )

