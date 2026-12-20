import os

import pandas as pd
import numpy as np
import pytest
from sqlalchemy import inspect, create_engine, text

from app.models import Base
import app.training as training


def test_model_metadata_contains_expected_tables(test_engine):
    expected_tables = {
        "snapshot_feature",
        "score",
        "journey_assignment",
        "model_registry",
        "campaign"
    }

    assert set(Base.metadata.tables) == expected_tables

    inspector = inspect(test_engine)
    assert set(inspector.get_table_names()) == expected_tables

    registry_columns = {
        column["name"]: column
        for column in inspector.get_columns("model_registry")
    }
    assert "accuracy_test" in registry_columns
    assert registry_columns["accuracy_test"]["nullable"] is True
    assert "is_promoted" in registry_columns
    assert registry_columns["is_promoted"]["nullable"] is False
    assert registry_columns["is_promoted"]["default"] is not None


def test_snapshot_feature_columns_match_existing_schema(test_engine):
    inspector = inspect(test_engine)
    columns = {
        column["name"]
        for column in inspector.get_columns("snapshot_feature")
    }
    assert columns == {
        "customer_id",
        "snapshot_date",
        "recency_days",
        "frequency_365d",
        "monetary_365d",
        "avg_basket_365d",
        "days_between_last_two_purchases",
        "categories_bought_365d",
        "share_discount_orders_90d",
        "email_open_rate_90d",
        "app_sessions_30d",
        "loyalty_points_balance",
        "label_churn"
    }


def test_training_result_includes_test_accuracy(tmp_path, monkeypatch):
    rows = []
    for month, label in [
        (1, 0), (2, 1), (3, 0), (4, 1), (5, 0), (6, 1), (7, 0)
    ]:
        row = {feature: 1 for feature in training.FEATURE_COLUMNS}
        row.update({
            "customer_id": f"C{month:03d}",
            "snapshot_date": f"2026-{month:02d}-01",
            "label_churn": label,
            "recency_days": 75 if month in {4, 6} else 30,
            "frequency_365d": 2 if month in {4, 6} else 3
        })
        rows.append(row)
    data_file = tmp_path / "training.csv"
    pd.DataFrame(rows).to_csv(data_file, index=False)

    class StubClassifier:
        def __init__(self, **kwargs):
            pass

        def fit(self, X, y, **kwargs):
            return self

        def predict_proba(self, X):
            return np.array([[0.2, 0.8], [0.8, 0.2]][:len(X)])

        def predict(self, X):
            return [1, 0][:len(X)]

    monkeypatch.setattr(training, "LGBMClassifier", StubClassifier)
    monkeypatch.setattr(training.joblib, "dump", lambda model, path: path)
    result = training.train_model(
        train_end="2026-07-01",
        valid_months=2,
        test_months=2,
        data_file=data_file,
        model_directory=tmp_path / "models"
    )

    assert result["accuracy_test"] == 1.0
    assert result["precision_top_decile"] == 1.0
    assert result["baseline_precision_top_decile"] == 1.0


def test_configured_database_matches_model_tables():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        pytest.skip("Set DATABASE_URL to check the live database schema")

    engine = create_engine(database_url)
    try:
        inspector = inspect(engine)
        expected_tables = set(Base.metadata.tables)
        assert expected_tables.issubset(set(inspector.get_table_names()))

        for table_name, table in Base.metadata.tables.items():
            actual_columns = {
                column["name"]
                for column in inspector.get_columns(table_name)
            }
            expected_columns = {column.name for column in table.columns}
            if table_name == "model_registry":
                missing_promotion_column = expected_columns - actual_columns
                if missing_promotion_column == {"is_promoted"}:
                    # This project deliberately leaves the configured database
                    # at the parent revision until the user approves migration.
                    with engine.connect() as connection:
                        revision = connection.execute(
                            text("SELECT version_num FROM alembic_version")
                        ).scalar_one()
                    assert revision == "b2c3d4e5f6a7"
                    expected_columns.remove("is_promoted")
            assert expected_columns.issubset(actual_columns)
    finally:
        engine.dispose()
