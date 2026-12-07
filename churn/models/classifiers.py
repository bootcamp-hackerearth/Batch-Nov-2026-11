"""F-03 Baseline and F-04 LightGBM churn classifiers with BaseChurnModel hierarchy (RET-CP-05)."""

from abc import ABC, abstractmethod
from datetime import datetime, timezone
import math
from typing import Any

from churn.config import RANDOM_SEED
from churn.models.model_registry import ModelRegistry

try:
    from lightgbm import LGBMClassifier as _LGBMClassifier  # type: ignore[import-not-found]
except ImportError:
    _LGBMClassifier = None


FEATURE_COLUMNS: list[str] = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "share_discount_orders_90d",
    "email_open_rate_90d",
    "app_sessions_30d",
    "loyalty_points_balance",
]


def _get_field(record: Any, field: str, default: Any = 0.0) -> Any:
    """Read a field from either a dict or a SnapshotFeature-like object."""
    if isinstance(record, dict):
        return record.get(field, default)
    return getattr(record, field, default)


def _extract_feature_row(record: Any, feature_names: list[str]) -> list[float]:
    """Convert a snapshot record into an ordered list of float features."""
    return [float(_get_field(record, name, 0.0)) for name in feature_names]


def _sigmoid(z: float) -> float:
    """Numerically stable logistic sigmoid."""
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    exp_z = math.exp(z)
    return exp_z / (1.0 + exp_z)


def top_decile_precision(y_true: list[int], y_scores: list[float]) -> float:
    """Compute precision in the top 10% highest-scored snapshots."""
    if len(y_true) != len(y_scores):
        raise ValueError("y_true and y_scores must have the same length.")
    if not y_true:
        raise ValueError("Cannot compute top_decile_precision on empty inputs.")

    k = max(1, math.ceil(0.10 * len(y_true)))
    ranked_indices = sorted(range(len(y_scores)), key=lambda i: y_scores[i], reverse=True)
    top_indices = ranked_indices[:k]
    return sum(int(y_true[i]) for i in top_indices) / k


class BaseChurnModel(ABC):
    """Abstract base class for RET-CP-05 churn models sharing evaluation and dunder methods."""

    def __init__(self, model_version: str = "v1.0.0") -> None:
        cleaned = model_version.strip()
        if not cleaned:
            raise ValueError("model_version cannot be empty.")
        self.model_version = cleaned

    @abstractmethod
    def predict_proba(self, snapshots: list[Any]) -> list[float]:
        """Return churn probability estimates in [0.0, 1.0] for each snapshot."""

    @abstractmethod
    def predict(self, snapshots: list[Any]) -> list[int]:
        """Predict binary churn labels (0 or 1) for a batch of snapshots."""

    def predict_one(self, snapshot: Any) -> int:
        """Predict binary churn label for a single snapshot."""
        return self.predict([snapshot])[0]

    def top_decile_precision(
        self,
        snapshots: list[Any],
        probs: list[float] | None = None,
    ) -> float:
        """Compute top-10% precision on labeled snapshots (used for Rule R-03 checks)."""
        scores = self.predict_proba(snapshots) if probs is None else probs
        y_true = [int(_get_field(rec, "label_churn")) for rec in snapshots]
        return top_decile_precision(y_true, scores)

    def __str__(self) -> str:
        return f"{type(self).__name__}(version={self.model_version})"

    def __repr__(self) -> str:
        return f"{type(self).__name__}(model_version={self.model_version!r})"


class BaselineChurnModel(BaseChurnModel):
    """F-03 rule-based churn baseline: recency_days > 60 AND frequency_365d <= 2."""

    def __init__(
        self,
        recency_cutoff: int = 60,
        frequency_cutoff: int = 2,
        model_version: str = "baseline-v1",
    ) -> None:
        super().__init__(model_version=model_version)
        self.recency_cutoff = recency_cutoff
        self.frequency_cutoff = frequency_cutoff

    def predict_one(self, snapshot: Any) -> int:
        """Predict churn (1) if recency_days > cutoff and frequency_365d <= cutoff, else 0."""
        recency = float(_get_field(snapshot, "recency_days", 0))
        frequency = float(_get_field(snapshot, "frequency_365d", 0))
        return 1 if (recency > self.recency_cutoff and frequency <= self.frequency_cutoff) else 0

    def predict(self, snapshots: list[Any]) -> list[int]:
        """Predict binary churn labels for a batch of snapshots."""
        return [self.predict_one(snap) for snap in snapshots]

    def predict_proba(self, snapshots: list[Any]) -> list[float]:
        """Return baseline churn probability estimates (0.85 if rule triggers, else 0.15)."""
        return [0.85 if self.predict_one(snap) == 1 else 0.15 for snap in snapshots]


class LightGBMChurnClassifier(BaseChurnModel):
    """F-04 gradient boosted churn classifier with pure-Python fallback for tiny/offline envs."""

    def __init__(
        self,
        model_version: str = "v1.0.0",
        features: list[str] | None = None,
        random_state: int = RANDOM_SEED,
        min_samples_for_lgbm: int = 20,
    ) -> None:
        super().__init__(model_version=model_version)
        self.features = list(features) if features is not None else list(FEATURE_COLUMNS)
        self.random_state = random_state
        self.min_samples_for_lgbm = min_samples_for_lgbm

        self._is_fitted: bool = False
        self._lgbm_model: Any = None
        self._means: list[float] = []
        self._stds: list[float] = []
        self._weights: list[float] = []
        self._bias: float = 0.0

    @property
    def using_lightgbm(self) -> bool:
        """Return True if the fitted backend is lightgbm.LGBMClassifier."""
        return self._lgbm_model is not None

    def fit(self, train_snapshots: list[Any]) -> "LightGBMChurnClassifier":
        """Fit the classifier on labeled snapshots (expects label_churn in each record)."""
        if not train_snapshots:
            raise ValueError("train_snapshots cannot be empty.")

        x_rows = [_extract_feature_row(rec, self.features) for rec in train_snapshots]
        y_vals = [int(_get_field(rec, "label_churn")) for rec in train_snapshots]

        if _LGBMClassifier is not None and len(x_rows) >= self.min_samples_for_lgbm and len(set(y_vals)) >= 2:
            model = _LGBMClassifier(
                n_estimators=50,
                learning_rate=0.08,
                num_leaves=15,
                random_state=self.random_state,
                verbose=-1,
            )
            model.fit(x_rows, y_vals)
            self._lgbm_model = model
        else:
            self._lgbm_model = None
            self._fit_logistic_fallback(x_rows, y_vals)

        self._is_fitted = True
        return self

    def _fit_logistic_fallback(
        self,
        x_rows: list[list[float]],
        y_vals: list[int],
        epochs: int = 250,
        lr: float = 0.2,
    ) -> None:
        """Fit a standardized logistic regression model when lightgbm is unavailable or data is tiny."""
        n_samples = len(x_rows)
        n_features = len(self.features)

        means = [sum(row[j] for row in x_rows) / n_samples for j in range(n_features)]
        stds = []
        for j in range(n_features):
            var = sum((row[j] - means[j]) ** 2 for row in x_rows) / n_samples
            std = math.sqrt(var)
            stds.append(std if std > 1e-9 else 1.0)

        x_norm = [[(row[j] - means[j]) / stds[j] for j in range(n_features)] for row in x_rows]
        weights = [0.0] * n_features
        bias = 0.0

        for _ in range(epochs):
            grad_w = [0.0] * n_features
            grad_b = 0.0
            for row, y in zip(x_norm, y_vals):
                pred = _sigmoid(sum(w * x for w, x in zip(weights, row)) + bias)
                err = pred - y
                grad_b += err
                for j in range(n_features):
                    grad_w[j] += err * row[j]
            bias -= lr * (grad_b / n_samples)
            for j in range(n_features):
                weights[j] -= lr * ((grad_w[j] / n_samples) + 1e-4 * weights[j])

        self._means = means
        self._stds = stds
        self._weights = weights
        self._bias = bias

    def predict_proba(self, snapshots: list[Any]) -> list[float]:
        """Return churn probability estimates in [0.0, 1.0] for each snapshot."""
        if not self._is_fitted:
            raise RuntimeError("Classifier must be fitted before calling predict_proba().")
        if not snapshots:
            return []

        x_rows = [_extract_feature_row(rec, self.features) for rec in snapshots]
        if self._lgbm_model is not None:
            probs = self._lgbm_model.predict_proba(x_rows)
            return [float(p[1]) for p in probs]

        results: list[float] = []
        for row in x_rows:
            norm_row = [(row[j] - self._means[j]) / self._stds[j] for j in range(len(self.features))]
            logit = sum(w * x for w, x in zip(self._weights, norm_row)) + self._bias
            results.append(_sigmoid(logit))
        return results

    def predict(self, snapshots: list[Any], threshold: float = 0.60) -> list[int]:
        """Predict binary churn labels using the given probability threshold."""
        return [1 if prob >= threshold else 0 for prob in self.predict_proba(snapshots)]

    def evaluate_against_baseline(
        self,
        snapshots: list[Any],
        baseline: BaselineChurnModel | None = None,
        min_lift: float = 0.10,
    ) -> dict[str, Any]:
        """Evaluate R-03: top-decile precision lift over BaselineChurnModel (>= 10%)."""
        base = baseline or BaselineChurnModel()
        model_prec = self.top_decile_precision(snapshots)
        base_prec = base.top_decile_precision(snapshots)
        lift = model_prec - base_prec
        return {
            "model_top_decile_precision": model_prec,
            "baseline_top_decile_precision": base_prec,
            "lift": lift,
            "passed_r03": lift >= min_lift,
        }

    def to_registry_entry(
        self,
        test_snapshots: list[Any],
        auc_test: float = 0.80,
        file_path: str = "artifacts/models/lgbm_churn.pkl",
        trained_at: str | None = None,
    ) -> ModelRegistry:
        """Build a ModelRegistry record from evaluated test snapshots."""
        prec_top_decile = self.top_decile_precision(test_snapshots)
        ts = trained_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return ModelRegistry(
            model_version=self.model_version,
            trained_at=ts,
            auc_test=auc_test,
            precision_top_decile=prec_top_decile,
            features=self.features,
            file_path=file_path,
        )
