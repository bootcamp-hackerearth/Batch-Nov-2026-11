
from churn.models.registry import ModelRegistry


def test_model_registry_stores_model_details():
    registry = ModelRegistry(
        model_version="v1",
        trained_at="2026-12-04",
        auc_test=0.85,
        precision_top_decile=0.72,
        features=["recency_days", "frequency_365d"],
        file_path="models/model.pkl",
    )

    assert registry.model_version == "v1"
    assert registry.trained_at == "2026-12-04"
    assert registry.auc_test == 0.85
    assert registry.precision_top_decile == 0.72
    assert registry.features == ["recency_days", "frequency_365d"]
    assert registry.file_path == "models/model.pkl"
