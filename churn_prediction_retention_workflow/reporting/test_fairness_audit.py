
import pandas as pd
import pytest

from churn_prediction_retention_workflow.reporting.fairness_audit import (
    calculate_group_metrics,
    run_fairness_audit,
    load_audit_data,
)


def test_group_metrics_calculate_correctly():
    data = pd.DataFrame({
        "label_churn": [1, 0, 1, 0],
        "churn_probability": [0.80, 0.20, 0.70, 0.10],
    })

    metrics = calculate_group_metrics(data)

    assert metrics["customer_count"] == 4
    assert metrics["actual_churned"] == 2
    assert metrics["actual_churn_rate"] == 0.50
    assert metrics["average_predicted_risk"] == pytest.approx(0.45)


def test_fairness_audit_includes_all_group_attributes():
    data = pd.DataFrame({
        "label_churn": [1, 0, 1, 0],
        "churn_probability": [0.80, 0.20, 0.70, 0.10],
        "gender": ["Female", "Male", "Female", "Male"],
        "age_group": ["18-29", "30-44", "18-29", "30-44"],
        "city": ["Chennai", "Delhi", "Chennai", "Delhi"],
        "customer_value_band": [
            "Gold", "Silver", "Gold", "Silver"
        ],
    })

    report = run_fairness_audit(data)

    assert set(report["group_attribute"]) == {
        "gender",
        "age_group",
        "city",
        "customer_value_band",
    }


def test_selection_rate_is_calculated_correctly():
    data = pd.DataFrame({
        "label_churn": [1, 0, 1, 0],
        "churn_probability": [0.80, 0.70, 0.20, 0.10],
    })

    metrics = calculate_group_metrics(data)

    assert metrics["selection_rate_at_060"] == 0.50


def test_group_size_is_correct():
    data = pd.DataFrame({
        "label_churn": [1, 0, 0],
        "churn_probability": [0.80, 0.30, 0.20],
    })

    metrics = calculate_group_metrics(data)

    assert metrics["customer_count"] == 3


def test_invalid_input_columns_are_rejected():
    data = pd.DataFrame({
        "label_churn": [1, 0],
        "churn_probability": [0.80, 0.20],
    })

    with pytest.raises(ValueError):
        run_fairness_audit(data)


def test_actual_project_data_loads():
    data = load_audit_data()

    assert len(data) == 17672
    assert data["label_churn"].notna().all()
    assert data["churn_probability"].between(0, 1).all()


def test_project_audit_has_no_selection_at_threshold():
    data = load_audit_data()

    report = run_fairness_audit(data)

    assert (report["selection_rate_at_060"] == 0).all()
