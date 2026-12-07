from dataclasses import dataclass, field
from datetime import datetime
import pandas as pd

class ModelPromotionError(Exception):
    """Raised when a candidate model fails promotion requirements."""

@dataclass
class ModelRegistry:
    """Track available model or rule versions."""

    model_name: str
    model_version: str
    created_at: datetime = field(default_factory=datetime.now)
    metrics: dict[str, float] = field(default_factory=dict)
    is_active: bool = True

    def activate(self) -> None:
        self.is_active = True

    def deactivate(self) -> None:
        self.is_active = False

    def __str__(self) -> str:
        status = "Active" if self.is_active else "Inactive"
        return f"{self.model_name} v{self.model_version} - {status}"

def predict_baseline(data: pd.DataFrame) -> pd.DataFrame:
    """Identify potentially high-risk customers using business rules."""

    required_columns = ["recency_days", "frequency_365d"]

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    result = data.copy()

    result["baseline_prediction"] = (
        (result["recency_days"] > 60)
        & (result["frequency_365d"] <= 2)
    ).astype(int)

    return result


def promote_model(
    candidate: ModelRegistry,
    baseline_precision: float,
    candidate_precision: float,
) -> ModelRegistry:
    """Promote a candidate only if precision improves by at least 10%."""

    if not 0 <= baseline_precision <= 1:
        raise ModelPromotionError("Invalid baseline precision")

    if not 0 <= candidate_precision <= 1:
        raise ModelPromotionError("Invalid candidate precision")

    required_precision = baseline_precision * 1.10

    if candidate_precision < required_precision:
        raise ModelPromotionError(
            "Model promotion rejected: "
            "Top-decile precision improvement is below 10%"
        )

    candidate.activate()
    candidate.metrics["top_decile_precision"] = candidate_precision

    return candidate