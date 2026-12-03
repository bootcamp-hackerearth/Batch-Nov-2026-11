from dataclasses import dataclass, field


@dataclass
class ModelRegistry:
    model_version: str
    trained_at: str
    auc_test: float
    precision_top_decile: float
    features: list[str] = field(default_factory=list)
    file_path: str = ""

    def __repr__(self) -> str:
        return (
            f"ModelRegistry(model_version={self.model_version!r}, "
            f"auc_test={self.auc_test:.4f}, precision_top_decile={self.precision_top_decile:.4f})"
        )


def is_eligible_for_promotion(
    model: ModelRegistry,
    baseline_precision: float,
    min_lift: float = 1.10,
) -> bool:
    if baseline_precision <= 0:
        return False
    return (model.precision_top_decile / baseline_precision) >= min_lift


def register_model(
    registry_list: list[ModelRegistry],
    model: ModelRegistry,
    baseline_precision: float | None = None,
    min_lift: float = 1.10,
) -> bool:
    if baseline_precision is not None and not is_eligible_for_promotion(model, baseline_precision, min_lift):
        return False
    registry_list.append(model)
    return True


def select_best_model(registry_list: list[ModelRegistry]) -> ModelRegistry | None:
    if not registry_list:
        return None
    return max(registry_list, key=lambda m: m.precision_top_decile)