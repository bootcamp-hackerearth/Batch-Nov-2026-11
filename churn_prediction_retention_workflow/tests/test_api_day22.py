
from unittest.mock import MagicMock, patch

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
