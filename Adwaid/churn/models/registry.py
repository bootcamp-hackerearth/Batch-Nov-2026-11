from dataclasses import dataclass, field


@dataclass
class ModelRegistry:
    
    version: str
    trained_at: str
    roc_auc: float
    precision: float
    features: list[str] = field(default_factory=list)
    artifact_path: str = ""


def is_eligible_for_promotion(model: ModelRegistry, baseline_precision: float) -> bool:
    return model.precision > baseline_precision


def register_model(registry: list[ModelRegistry], model: ModelRegistry, baseline_precision: float) -> bool:
    if not is_eligible_for_promotion(model, baseline_precision):
        return False
    registry.append(model)
    return True


if __name__ == "__main__":
    sample_registry: list[ModelRegistry] = []
    m1 = ModelRegistry("v1.0", "2026-10-01T00:00:00Z", 0.84, 0.34, ["recency_days", "frequency_365d"], "models/v1.pkl")
    m2 = ModelRegistry("v0.8", "2026-09-15T00:00:00Z", 0.71, 0.22, ["recency_days"], "models/v08.pkl")
    print("m1 registered:", register_model(sample_registry, m1, baseline_precision=0.28))
    print("m2 registered:", register_model(sample_registry, m2, baseline_precision=0.28))
    print("Registry count:", len(sample_registry))