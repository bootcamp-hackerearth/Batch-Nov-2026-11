
from datetime import date
from decimal import Decimal

import pytest

from churn import create_app
from churn.extensions import db
from churn.models.customer_profile import CustomerProfileModel
from churn.models.journey_assignment import JourneyAssignmentModel
from churn.models.score import ScoreModel


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():

        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def add_customer(
    customer_id,
    value_band="Gold",
    opted_out=False,
    churn_probability="0.80",
    reason="price"
):
    # Add customer profile
    db.session.add(
        CustomerProfileModel(
            customer_id=customer_id,
            value_band=value_band,
            opted_out=opted_out
        )
    )

    # Add customer churn score
    db.session.add(
        ScoreModel(
            customer_id=customer_id,
            score_date=date(2026, 12, 1),
            model_version="v1",
            churn_probability=Decimal(churn_probability),
            reason_1="Purchase frequency dropped",
            reason_2="High recency",
            reason_3="Low engagement",
            top_reason_category=reason
        )
    )


def add_eligible_customers():
    # Create 10 eligible Gold customers
    for i in range(1, 11):
        add_customer(
            customer_id=f"C{i:03}",
            value_band="Gold",
            churn_probability="0.80",
            reason="price"
        )

    db.session.commit()


def valid_payload():
    return {
        "campaign_id": "CAMPAIGN_001",
        "min_probability": 0.60,
        "bands": ["Gold", "Platinum"],
        "control_pct": 20,
        "seed": 42
    }


def test_campaign_creation_returns_201(client, app):

    with app.app_context():
        add_eligible_customers()

    response = client.post(
        "/api/v1/campaigns",
        json=valid_payload()
    )

    assert response.status_code == 201

    assert response.get_json() == {
        "eligible": 10,
        "treatment": 8,
        "control": 2
    }

    # Verify assignments were saved in the database
    with app.app_context():

        assignments = db.session.execute(
            db.select(JourneyAssignmentModel)
        ).scalars().all()

        assert len(assignments) == 10


def test_invalid_json_returns_400(client):

    response = client.post(
        "/api/v1/campaigns",
        data="this is not JSON",
        content_type="application/json"
    )

    assert response.status_code == 400


def test_missing_campaign_id_returns_400(client):

    payload = valid_payload()
    payload.pop("campaign_id")

    response = client.post(
        "/api/v1/campaigns",
        json=payload
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    "control_pct",
    [5, 9, 51, 100, 0]
)
def test_invalid_control_percentage_returns_422(
    client,
    control_pct
):

    payload = valid_payload()
    payload["control_pct"] = control_pct

    response = client.post(
        "/api/v1/campaigns",
        json=payload
    )

    assert response.status_code == 422


def test_duplicate_campaign_returns_409(client, app):

    with app.app_context():
        add_eligible_customers()

    first_response = client.post(
        "/api/v1/campaigns",
        json=valid_payload()
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/v1/campaigns",
        json=valid_payload()
    )

    assert second_response.status_code == 409


def test_control_group_receives_no_offer(client, app):

    with app.app_context():
        add_eligible_customers()

    response = client.post(
        "/api/v1/campaigns",
        json=valid_payload()
    )

    assert response.status_code == 201

    with app.app_context():

        assignments = db.session.execute(
            db.select(JourneyAssignmentModel)
        ).scalars().all()

        control_assignments = [
            assignment
            for assignment in assignments
            if assignment.assignment_group == "control"
        ]

        assert len(control_assignments) == 2

        for assignment in control_assignments:
            assert assignment.offer_code is None


def test_treatment_group_receives_correct_offer(client, app):

    with app.app_context():
        add_eligible_customers()

    response = client.post(
        "/api/v1/campaigns",
        json=valid_payload()
    )

    assert response.status_code == 201

    with app.app_context():

        assignments = db.session.execute(
            db.select(JourneyAssignmentModel)
        ).scalars().all()

        treatment_assignments = [
            assignment
            for assignment in assignments
            if assignment.assignment_group == "treatment"
        ]

        assert len(treatment_assignments) == 8

        for assignment in treatment_assignments:
            assert assignment.offer_code == "DISCOUNT_10"


def test_ineligible_customers_are_not_assigned(client, app):

    with app.app_context():

        # Eligible customer
        add_customer("C001", "Gold", False, "0.80")

        # Silver customer
        add_customer("C002", "Silver", False, "0.90")

        # Opted-out customer
        add_customer("C003", "Gold", True, "0.90")

        # Low churn probability
        add_customer("C004", "Gold", False, "0.40")

        db.session.commit()

    response = client.post(
        "/api/v1/campaigns",
        json=valid_payload()
    )

    assert response.status_code == 201

    assert response.get_json() == {
        "eligible": 1,
        "treatment": 1,
        "control": 0
    }

    with app.app_context():

        assignments = db.session.execute(
            db.select(JourneyAssignmentModel)
        ).scalars().all()

        assert len(assignments) == 1
        assert assignments[0].customer_id == "C001"
