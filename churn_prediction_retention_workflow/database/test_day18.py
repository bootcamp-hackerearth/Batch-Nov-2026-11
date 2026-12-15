
from datetime import date, datetime
from decimal import Decimal

from database.connection import SessionLocal
from database.journey_assignment_model import JourneyAssignmentModel
from database.model_registry_model import ModelRegistryModel

session = SessionLocal()

try:
    journey = JourneyAssignmentModel(
        campaign_id="TEST_CAMPAIGN",
        customer_id="TEST002",
        group="treatment",
        offer_code="DISCOUNT_OFFER",
        entered_at=date(2026, 12, 14),
        retained_90d=None
    )

    model = ModelRegistryModel(
        model_version="test_v1",
        trained_at=datetime(2026, 12, 14, 10, 0),
        auc_test=Decimal("0.7101"),
        precision_top_decile=Decimal("0.3729"),
        features={
            "feature_1": "recency_days",
            "feature_2": "frequency_365d"
        },
        file_path="models/test_v1.pkl"
    )

    session.add_all([journey, model])
    session.commit()

    print("Journey assignment inserted successfully!")
    print("Customer:", journey.customer_id)
    print("Group:", journey.group)

    print("\nModel registry inserted successfully!")
    print("Version:", model.model_version)
    print("AUC:", model.auc_test)
    print("Features:", model.features)

except Exception as error:
    session.rollback()
    print("Error:", error)

finally:
    session.close()
