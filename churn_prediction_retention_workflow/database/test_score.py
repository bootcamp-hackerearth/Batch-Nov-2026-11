
from datetime import date
from decimal import Decimal

from database.connection import SessionLocal
from database.score_model import ScoreModel

session = SessionLocal()

try:
    record = ScoreModel(
        customer_id="TEST001",
        score_date=date(2026, 12, 14),
        churn_probability=Decimal("0.7850"),
        reason_1="Low purchase frequency",
        reason_2="Reduced app activity",
        reason_3="High discount dependency",
        model_version="v1.0"
    )

    session.add(record)
    session.commit()

    result = session.query(ScoreModel).filter_by(
        customer_id="TEST001",
        score_date=date(2026, 12, 14)
    ).first()

    print("Score record inserted successfully!")
    print("Customer ID:", result.customer_id)
    print("Churn Probability:", result.churn_probability)
    print("Model Version:", result.model_version)

except Exception as error:
    session.rollback()
    print("Error:", error)

finally:
    session.close()
