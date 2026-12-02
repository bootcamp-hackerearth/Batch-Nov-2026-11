
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any


@dataclass
class ModelRegistry:
    model_version: str
    trained_at: datetime
    auc_test: Decimal
    precision_top_decile: Decimal
    features: dict[str, Any]
    file_path: str