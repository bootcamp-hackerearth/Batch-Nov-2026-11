from api.app import app


def test_latest_model_metrics():
    client = app.test_client()

    response = client.get("/api/v1/models/latest/metrics")

    assert response.status_code == 200

    data = response.get_json()

    assert "auc_test" in data
    assert "precision_top_decile" in data
    assert "baseline_precision_top_decile" in data


def test_customer_score_valid_customer():
    client = app.test_client()

    response = client.get(
        "/api/v1/customers/CUST00001/score"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert "churn_probability" in data
    assert "reasons" in data
    assert "score_date" in data

    assert len(data["reasons"]) == 3


def test_customer_score_unknown_customer():
    client = app.test_client()

    response = client.get(
        "/api/v1/customers/INVALID_CUSTOMER/score"
    )

    assert response.status_code == 404