import pytest
from Adwaid.churn.app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


# Test 1: Invalid campaign control percentage
def test_campaign_invalid_control(client):

    response = client.post("/api/v1/campaigns",
        json={
            "campaign_id": "CMP001",
            "control_pct": 5
        }
    )

    assert response.status_code == 422


# Test 2: Unknown campaign
def test_unknown_campaign(client):

    response = client.get("/api/v1/campaigns/CMP999/uplift"
    )

    assert response.status_code == 404

    assert response.get_json()["error"] == "Unknown campaign"


# Test 3: Unknown customer
def test_unknown_customer(client):

    response = client.get("/api/v1/customers/C999/score"
    )

    assert response.status_code == 404

    assert response.get_json()["error"] == "Unknown customer"


# Test 4: Model metrics API response
def test_latest_model_metrics(client):

    response = client.get("/api/v1/models/latest/metrics"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert "auc_test" in data
    assert "precision_top_decile" in data
