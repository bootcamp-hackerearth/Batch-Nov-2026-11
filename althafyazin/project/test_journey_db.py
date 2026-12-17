
from datetime import date

from churn.create_tables import app
from churn.extensions import db
from churn.models.journey_assignment import JourneyAssignmentModel


with app.app_context():

    assignment = JourneyAssignmentModel(
        campaign_id="CAM001",
        customer_id="C001",
        assignment_group="treatment",
        offer_code="DISCOUNT10",
        entered_at=date(2026, 12, 17),
        retained_90d=None
    )

    db.session.add(assignment)
    db.session.commit()

    print("Assignment inserted successfully!")

    result = db.session.get(
        JourneyAssignmentModel,
        ("CAM001", "C001")
    )

    print("Campaign:", result.campaign_id)
    print("Customer:", result.customer_id)
    print("Group:", result.assignment_group)
    print("Offer:", result.offer_code)

    db.session.delete(result)
    db.session.commit()

    print("Test record deleted successfully!")
