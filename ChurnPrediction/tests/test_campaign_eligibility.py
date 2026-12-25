from datetime import date
from sqlalchemy import insert, select, update

from app.models import SnapshotFeature, journey_assignment, score
from app.routes.campaigns import check_offer_cost_guardrail


def test_campaign_customer_eligibility(client):
    engine = client.application.extensions["database_engine"]
    with engine.begin() as connection:
        _insert_test_customers(connection)

    response = client.post(
        "/api/v1/campaigns",
        json={
            "campaign_id": "TEST_CAMPAIGN",
            "min_probability": 0.60,
            "bands": ["Gold", "Platinum"],
            "control_pct": 50,
            "seed": 42
        }
    )

    assert response.status_code == 201

    data = response.json

    assert data["eligible"] == 2

    with engine.connect() as connection:
        assigned_customers = connection.execute(
            select(journey_assignment.c.customer_id)
            .where(
                journey_assignment.c.campaign_id
                == "TEST_CAMPAIGN"
            )
        ).scalars().all()

    assert set(assigned_customers) == {"C001", "C004"}

def test_control_assignment_is_reproducible(client):
    engine = client.application.extensions["database_engine"]
    with engine.begin() as connection:
        _insert_test_customers(connection)

    control_groups = []

    for campaign_id in ["TEST_CAMPAIGN_A", "TEST_CAMPAIGN_B"]:
        response = client.post(
            "/api/v1/campaigns",
            json={
                "campaign_id": campaign_id,
                "min_probability": 0.60,
                "bands": ["Gold", "Platinum"],
                "control_pct": 50,
                "seed": 42
            }
        )

        assert response.status_code == 201

        with engine.connect() as connection:
            control_ids = connection.execute(
                select(journey_assignment.c.customer_id)
                .where(
                    journey_assignment.c.campaign_id == campaign_id,
                    journey_assignment.c.group == "control"
                )
            ).scalars().all()

        control_groups.append(set(control_ids))

    assert control_groups[0] == control_groups[1]
    assert len(control_groups[0]) == 1

def test_campaign_uplift_calculation(client):
    engine = client.application.extensions["database_engine"]
    with engine.begin() as connection:
        _insert_test_customers(connection)

    # Create a campaign with two eligible customers
    response = client.post(
        "/api/v1/campaigns",
        json={
            "campaign_id": "UPLIFT_TEST",
            "min_probability": 0.60,
            "bands": ["Gold", "Platinum"],
            "control_pct": 50,
            "seed": 42
        }
    )

    assert response.status_code == 201

    # Set treatment retention to 100%
    # Set control retention to 0%
    with engine.begin() as connection:
        connection.execute(
            update(journey_assignment)
            .where(
                journey_assignment.c.campaign_id == "UPLIFT_TEST",
                journey_assignment.c.group == "treatment"
            )
            .values(retained_90d=True)
        )

        connection.execute(
            update(journey_assignment)
            .where(
                journey_assignment.c.campaign_id == "UPLIFT_TEST",
                journey_assignment.c.group == "control"
            )
            .values(retained_90d=False)
        )

    # Check uplift API
    response = client.get(
        "/api/v1/campaigns/UPLIFT_TEST/uplift"
    )

    assert response.status_code == 200

    data = response.json

    assert data["treatment_retention_rate"] == 1.0
    assert data["control_retention_rate"] == 0.0
    assert data["uplift"] == 1.0

def test_offer_cost_guardrail():
    # Offer cost is within the 8% limit
    assert check_offer_cost_guardrail(80, 1000) is True

    # Offer cost exceeds the 8% limit
    assert check_offer_cost_guardrail(100, 1000) is False

    # Offer cost is exactly at the 8% limit
    assert check_offer_cost_guardrail(80, 1000) is True


def _insert_test_customers(connection):
    customers = [
        ("C001", 80000, 0.80),
        ("C002", 80000, 0.50),
        ("C003", 60000, 0.90),
        ("C004", 90000, 0.75),
    ]

    for customer_id, spend, probability in customers:
        connection.execute(
            insert(SnapshotFeature).values(
                customer_id=customer_id,
                snapshot_date=date(2026, 10, 1),
                monetary_365d=spend
            )
        )
        connection.execute(
            insert(score).values(
                customer_id=customer_id,
                score_date=date(2026, 10, 1),
                churn_probability=probability,
                reason_1="recency"
            )
        )