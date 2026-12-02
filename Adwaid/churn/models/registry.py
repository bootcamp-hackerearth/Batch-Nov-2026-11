from dataclasses import dataclass


@dataclass
class ModelRegistry:
    model_version: str
    trained_at: str
    auc_test: float
    precision_top_decile: float
    features: list[str]
    file_path: str


if __name__ == "__main__":
   
    entry = ModelRegistry(
        model_version="v1.0",
        trained_at="2026-12-02",
        auc_test=0.82,
        precision_top_decile=0.45,
        features=["recency_days", "frequency_365d", "monetary_365d"],
        file_path="models/churn_v1.pkl",
    )
    print(entry)