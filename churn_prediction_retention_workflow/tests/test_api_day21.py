
import pytest

from api.app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_campaign_control_pct_below_minimum_returns_422(client):
    response = client.post(
        "/api/v1/campaigns",
        json={
            "campaign_id": "DAY21_INVALID_LOW",
            "control_pct": 5,
        },
    )

    assert response.status_code == 422


def test_campaign_control_pct_above_maximum_returns_422(client):
    response = client.post(
        "/api/v1/campaigns",
        json={
            "campaign_id": "DAY21_INVALID_HIGH",
            "control_pct": 60,
        },
    )

    assert response.status_code == 422


@pytest.mark.parametrize("control_pct", [10, 20, 50])
def test_campaign_valid_control_pct_returns_201(client, control_pct):
    response = client.post(
        "/api/v1/campaigns",
        json={
            "campaign_id": f"DAY21_VALID_{control_pct}",
            "control_pct": control_pct,
        },
    )

    assert response.status_code == 201

    data = response.get_json()
    assert data["campaign_id"] == f"DAY21_VALID_{control_pct}"
    assert data["eligible"] == 0
    assert data["treatment"] == 0
    assert data["control"] == 0
