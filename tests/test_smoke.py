"""Smoke tests verifying all 5 RET-CP-05 modules and locked function signatures."""

import inspect

from churn import config, data_features, journeys, model_gate, reporting, sample_data, scoring


def test_config_constants_locked() -> None:
    assert config.CHURN_DAYS == 90
    assert config.ACTIVE_DAYS == 365
    assert config.SCORE_THRESHOLD == 0.60
    assert config.ELIGIBLE_BANDS == ("Gold", "Platinum")
    assert config.CONTROL_PCT == 20
    assert config.CONTROL_PCT_MIN == 10
    assert config.CONTROL_PCT_MAX == 50
    assert config.GUARDRAIL_PCT == 0.08
    assert config.PROMOTION_LIFT == 1.10
    assert config.RANDOM_SEED == 42


def test_sample_data_present() -> None:
    assert len(sample_data.SAMPLE_CUSTOMERS) >= 6
    assert len(sample_data.SAMPLE_TRANSACTIONS) >= 8


def test_locked_signatures() -> None:
    assert list(inspect.signature(data_features.compute_churn_label).parameters) == [
        "transactions",
        "customer_id",
        "snapshot_date",
    ]
    assert list(inspect.signature(data_features.build_snapshot_features).parameters) == [
        "customers",
        "transactions",
        "snapshot_date",
    ]
    assert list(inspect.signature(model_gate.predict_baseline_churn).parameters) == [
        "feature_row",
    ]
    assert list(inspect.signature(model_gate.evaluate_promotion_gate).parameters) == [
        "model_precision",
        "baseline_precision",
    ]
    assert list(inspect.signature(scoring.score_customers).parameters) == [
        "snapshot_features",
        "score_date",
        "model_version",
    ]
    assert list(inspect.signature(journeys.is_eligible_for_journey).parameters) == [
        "score_row",
        "customer_row",
        "min_probability",
    ]
    assert list(inspect.signature(journeys.select_offer_code).parameters) == [
        "top_reason_category",
    ]
    assert list(inspect.signature(journeys.create_campaign_assignments).parameters) == [
        "scores",
        "customers",
        "campaign_id",
        "control_pct",
        "seed",
        "entered_at",
    ]
    assert list(inspect.signature(reporting.calculate_uplift_report).parameters) == [
        "retained_treatment",
        "n_treatment",
        "retained_control",
        "n_control",
    ]
    assert list(inspect.signature(reporting.compute_expected_value_saved).parameters) == [
        "treated_customers",
    ]
    assert list(inspect.signature(reporting.evaluate_cost_guardrail).parameters) == [
        "offer_cost",
        "expected_value_saved",
    ]
