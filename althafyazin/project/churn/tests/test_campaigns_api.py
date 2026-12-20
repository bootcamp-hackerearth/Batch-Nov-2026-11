
from datetime import date
from decimal import Decimal

import pytest

from churn import create_app
from churn.extensions import db

from churn.models.customer_profile import CustomerProfileModel
from churn.models.journey_assignment import JourneyAssignmentModel
from churn.models.score import ScoreModel
from churn.models.snapshot_feature import SnapshotFeatureModel
from churn.models.offer_cost import OfferCostModel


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
    db.session.add(
        CustomerProfileModel(
            customer_id=customer_id,
            value_band=value_band,
            opted_out=opted_out
        )
    )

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
    for i in range(1, 11):
        add_customer(
            customer_id=f"C{i:03}",
            value_band="Gold",
            churn_probability="0.80",
            reason="price"
        )

    db.session.commit()


def add_campaign_assignment(
    campaign_id,
    customer_id,
    assignment_group,
    retained_90d=None,
    offer_code=None
):
    db.session.add(
        JourneyAssignmentModel(
            campaign_id=campaign_id,
            customer_id=customer_id,
            assignment_group=assignment_group,
            offer_code=offer_code,
            entered_at=date(2026, 12, 20),
            retained_90d=retained_90d
        )
    )


def add_guardrail_data(customer_ids):
    """
    Add the score, snapshot and offer-cost records
    required by the completed uplift API.
    """

    for customer_id in customer_ids:

        db.session.add(
            ScoreModel(
                customer_id=customer_id,
                score_date=date(2026, 12, 1),
                model_version="v1",
                churn_probability=Decimal("0.80"),
                reason_1="Purchase frequency dropped",
                reason_2="High recency",
                reason_3="Low engagement",
                top_reason_category="price"
            )
        )

        db.session.add(
            SnapshotFeatureModel(
                customer_id=customer_id,
                snapshot_date=date(2026, 12, 1),
                recency_days=75,
                frequency_365d=3,
                monetary_365d=Decimal("1000.00"),
                avg_basket_365d=Decimal("100.00"),
                days_between_last_two_purchases=30,
                share_discount_orders_90d=Decimal("0.60"),
                categories_bought_365d=3,
                email_open_rate_90d=Decimal("0.10"),
                app_sessions_30d=0,
                loyalty_points_balance=100,
                label_churn=True
            )
        )

    db.session.add(
        OfferCostModel(
            offer_code="DISCOUNT_10",
            estimated_cost=Decimal("100.00"),
            is_sample=True
        )
    )


def valid_payload():
    return {
        "campaign_id": "CAMPAIGN_001",
        "min_probability": 0.60,
        "bands": ["Gold", "Platinum"],
        "control_pct": 20,
        "seed": 42
    }


# --------------------------------------------------
# CAMPAIGN CREATION API TESTS
# --------------------------------------------------

def test_campaign_creation_returns_201(client, app):

    with app.app_context():
        add_eligible_customers()

    response = client.post(
        "/api/v1/campaigns",
        json=valid_payload()
    )

    assert response.status_code == 201

    assert response.get_json() == {
        "campaign_id": "CAMPAIGN_001",
        "eligible": 10,
        "treatment": 8,
        "control": 2,
        "min_probability": 0.6
    }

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

        add_customer("C001", "Gold", False, "0.80")
        add_customer("C002", "Silver", False, "0.90")
        add_customer("C003", "Gold", True, "0.90")
        add_customer("C004", "Gold", False, "0.40")

        db.session.commit()

    response = client.post(
        "/api/v1/campaigns",
        json=valid_payload()
    )

    assert response.status_code == 201

    assert response.get_json() == {
        "campaign_id": "CAMPAIGN_001",
        "eligible": 1,
        "treatment": 1,
        "control": 0,
        "min_probability": 0.6
    }

    with app.app_context():

        assignments = db.session.execute(
            db.select(JourneyAssignmentModel)
        ).scalars().all()

        assert len(assignments) == 1
        assert assignments[0].customer_id == "C001"


# --------------------------------------------------
# CAMPAIGN UPLIFT API TESTS
# --------------------------------------------------

def test_uplift_returns_404_for_unknown_campaign(client):

    response = client.get(
        "/api/v1/campaigns/UNKNOWN_CAMPAIGN/uplift"
    )

    assert response.status_code == 404

    assert response.get_json() == {
        "error": "Campaign not found."
    }


def test_uplift_returns_pending_when_outcomes_are_null(
    client,
    app
):

    with app.app_context():

        for i in range(1, 4):
            add_campaign_assignment(
                "CAMPAIGN_002",
                f"T{i}",
                "treatment",
                retained_90d=None,
                offer_code="DISCOUNT_10"
            )

        for i in range(1, 3):
            add_campaign_assignment(
                "CAMPAIGN_002",
                f"C{i}",
                "control",
                retained_90d=None
            )

        db.session.commit()

    response = client.get(
        "/api/v1/campaigns/CAMPAIGN_002/uplift"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "outcomes_pending"
    assert data["eligible"] == 5
    assert data["treatment"] == 3
    assert data["control"] == 2
    assert data["pending_outcomes"] == 5
    assert data["uplift"] is None


def test_uplift_calculates_completed_outcomes(
    client,
    app
):

    with app.app_context():

        # Treatment group
        add_campaign_assignment(
            "CAMPAIGN_003",
            "T1",
            "treatment",
            True,
            "DISCOUNT_10"
        )

        add_campaign_assignment(
            "CAMPAIGN_003",
            "T2",
            "treatment",
            True,
            "DISCOUNT_10"
        )

        add_campaign_assignment(
            "CAMPAIGN_003",
            "T3",
            "treatment",
            False,
            "DISCOUNT_10"
        )

        # Control group
        add_campaign_assignment(
            "CAMPAIGN_003",
            "C1",
            "control",
            True
        )

        add_campaign_assignment(
            "CAMPAIGN_003",
            "C2",
            "control",
            False
        )

        # Required data for guardrail calculation
        add_guardrail_data(["T1", "T2", "T3"])

        db.session.commit()

    response = client.get(
        "/api/v1/campaigns/CAMPAIGN_003/uplift"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "completed"
    assert data["eligible"] == 5
    assert data["treatment"] == 3
    assert data["control"] == 2

    assert data["retained_treatment"] == 2
    assert data["retained_control"] == 1

    assert data["treatment_rate"] == pytest.approx(2 / 3)
    assert data["control_rate"] == pytest.approx(1 / 2)
    assert data["uplift"] == pytest.approx(1 / 6)

    assert data["ci_low"] is not None
    assert data["ci_high"] is not None

    # Guardrail-related checks
    assert data["offer_cost"] == 300.00
    assert data["value_saved"] == 2400.00
    assert data["max_offer_cost"] == 192.00
    assert data["guardrail_ok"] is False

    assert data["cost_type"] == "sample_estimate"
    assert data["value_saved_type"] == "expected_value_proxy"


def test_uplift_returns_422_when_control_group_missing(
    client,
    app
):

    with app.app_context():

        add_campaign_assignment(
            "CAMPAIGN_004",
            "T1",
            "treatment",
            retained_90d=True,
            offer_code="DISCOUNT_10"
        )

        db.session.commit()

    response = client.get(
        "/api/v1/campaigns/CAMPAIGN_004/uplift"
    )

    assert response.status_code == 422

    assert response.get_json() == {
        "error": "Both treatment and control groups are required."
    }
