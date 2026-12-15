from extensions import db


class JourneyAssignment(db.Model):

    __tablename__ = "journey_assignment"

    campaign_id = db.Column(
        db.String(50),
        primary_key=True
    )

    customer_id = db.Column(
        db.String(50),
        primary_key=True
    )

    group = db.Column(
        db.String(20)
    )

    offer_code = db.Column(
        db.String(50)
    )

    entered_at = db.Column(
        db.Date
    )

    retained_90d = db.Column(
        db.Boolean
    )

    def __repr__(self):
        return f"<JourneyAssignment {self.customer_id}>"