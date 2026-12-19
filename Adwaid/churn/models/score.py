from Adwaid.churn.extensions import db


class Score(db.Model):
    __tablename__ = "score"

    customer_id = db.Column(db.String(32), primary_key=True)
    score_date = db.Column(db.Date, primary_key=True)

    churn_probability = db.Column(db.Numeric(5, 4), nullable=False)
    reason_1 = db.Column(db.String(255), nullable=True)
    reason_2 = db.Column(db.String(255), nullable=True)
    reason_3 = db.Column(db.String(255), nullable=True)
    model_version = db.Column(db.String(64), nullable=False)

    __table_args__ = (
        db.CheckConstraint(
            "churn_probability >= 0 AND churn_probability <= 1",
            name="ck_score_prob_range",
        ),
    )