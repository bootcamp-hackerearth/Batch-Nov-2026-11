
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pandas as pd

from churn_prediction_retention_workflow.api import app as app_module


def test_unknown_campaign_returns_404():
    mock_session = MagicMock()
    mock_session.__enter__.return_value.query.return_value.filter_by.return_value.all.return_value = []

    with patch.object(
        app_module,
        "SessionLocal",
        return_value=mock_session
    ):
        client = app_module.app.test_client()

        response = client.get(
            "/api/v1/campaigns/UNKNOWN_CAMPAIGN/uplift"
        )

    assert response.status_code == 404
    assert response.get_json()["error"] == "Campaign not found"


def test_successful_campaign_uplift_returns_200():
    mock_session = MagicMock()

    mock_assignment = SimpleNamespace(
        campaign_id="TEST_CAMPAIGN",
        customer_id="CUST001",
        group="treatment",
        entered_at=pd.Timestamp("2025-01-01").date()
    )

    mock_control = SimpleNamespace(
        campaign_id="TEST_CAMPAIGN",
        customer_id="CUST002",
        group="control",
        entered_at=pd.Timestamp("2025-01-01").date()
    )

    mock_session.__enter__.return_value.query.return_value.filter_by.return_value.all.return_value = [
        mock_assignment,
        mock_control
    ]

    transactions = pd.DataFrame({
        "customer_id": ["CUST001", "CUST002"],
        "transaction_date": ["2025-02-01", "2025-02-10"],
        "amount": [100.0, 120.0]
    })

    scores = pd.DataFrame({
        "customer_id": ["CUST001", "CUST002"],
        "churn_probability": [0.80, 0.70]
    })

    uplift_report = {
        "treatment_retention_rate": 1.0,
        "control_retention_rate": 1.0,
        "uplift": 0.0,
        "ci_low": 0.0,
        "ci_high": 0.0
    }

    treated_customers = pd.DataFrame({
        "churn_probability": [0.80],
        "customer_12_month_spend": [1000.0]
    })

    with (
        patch.object(
            app_module,
            "SessionLocal",
            return_value=mock_session
        ),
        patch.object(
            app_module.pd,
            "read_csv",
            side_effect=[transactions, scores]
        ),
        patch.object(
            app_module,
            "measure_90_day_retention",
            return_value=pd.DataFrame()
        ),
        patch.object(
            app_module,
            "calculate_uplift",
            return_value=uplift_report
        ),
        patch.object(
            app_module,
            "prepare_treated_customers",
            return_value=treated_customers
        )
    ):
        client = app_module.app.test_client()

        response = client.get(
            "/api/v1/campaigns/TEST_CAMPAIGN/uplift"
        )

    assert response.status_code == 200

    data = response.get_json()

    assert data["campaign_id"] == "TEST_CAMPAIGN"
    assert data["treatment_rate"] == 1.0
    assert data["control_rate"] == 1.0
    assert data["uplift"] == 0.0
    assert data["ci_low"] == 0.0
    assert data["ci_high"] == 0.0
    assert data["value_saved"] == 800.0
    assert data["offer_cost"] is None
    assert data["guardrail_ok"] is None
