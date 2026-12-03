from datetime import datetime
from models.registry import ModelRegistry

def test_model_registry_fields():
    registry = ModelRegistry(
        model_version="v1",
        trained_at=datetime(2026, 12, 2, 10, 0),
        auc_test=0.91,
        precision_top_decile=0.35,
        features=["recency_days", "frequency_365d"],
        file_path="models/v1.txt"
    )

    assert registry.model_version == "v1"
    assert registry.auc_test == 0.91
    assert registry.precision_top_decile == 0.35
    assert registry.features == ["recency_days", "frequency_365d"]
    assert registry.file_path == "models/v1.txt"