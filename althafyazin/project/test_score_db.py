from datetime import date
from decimal import Decimal

from churn.create_tables import app
from churn.extensions import db
from churn.models.score import ScoreModel


with app.app_context():

    score = ScoreModel(
        customer_id="C001",
        score_date=date(2026, 12, 17),
        model_version="v1",
        churn_probability=Decimal("0.8500"),
        reason_1="Low purchase frequency",
        reason_2="High recency",
        reason_3="Reduced app activity"
    )

    db.session.add(score)
    db.session.commit()

    print("Score inserted successfully!")

    result = db.session.get(
        ScoreModel,
        ("C001", date(2026, 12, 17), "v1")
    )

    print("Customer:", result.customer_id)
    print("Churn probability:", result.churn_probability)
    print("Reason 1:", result.reason_1)

    db.session.delete(result)
    db.session.commit()

    print("Test record deleted successfully!")