from datetime import datetime, timezone
from Adwaid.churn.extensions import db


class JourneyAssignment(db.Model):
    __tablename__ = "journey_assignment"

    campaign_id = db.Column(db.String(32), primary_key=True)
    customer_id = db.Column(db.String(32), primary_key=True)

    group_name = db.Column("group", db.String(16), nullable=False)
    offer_code = db.Column(db.String(64), nullable=True)
    entered_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    retained_90d = db.Column(db.Integer, nullable=True)