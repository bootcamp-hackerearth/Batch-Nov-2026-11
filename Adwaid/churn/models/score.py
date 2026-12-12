from extensions import db


class Score(db.Model):

    __tablename__ = "score"

    customer_id = db.Column(
        db.String(50),
        primary_key=True
    )

    score_date = db.Column(
        db.Date,
        primary_key=True
    )

    churn_probability = db.Column(
        db.Numeric(5, 4)
    )

    reason_1 = db.Column(
        db.Text
    )

    reason_2 = db.Column(
        db.Text
    )

    reason_3 = db.Column(
        db.Text
    )

    model_version = db.Column(
        db.String(50)
    )

    def __repr__(self):
        return f"<Score {self.customer_id}>"