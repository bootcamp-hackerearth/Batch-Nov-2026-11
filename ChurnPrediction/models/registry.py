from dataclasses import dataclass
from datetime import datetime

@dataclass
class ModelRegistry:
    model_version: str
    trained_at: datetime
    auc_test: float
    precision_top_decile: float
    features: list[str]
    file_path: str
