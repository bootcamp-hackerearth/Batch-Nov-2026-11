# Day 9 Notes — Classes & Objects: OOP Introduction (W2D4 / S1-T25)

## Core OOP Concepts in Python

- **Class & Object**: A `class` is a blueprint (e.g., `Book` or `BaselineChurnModel`), and an **object** (instance) is a concrete item created from that blueprint (`b = Book(...)`) with its own data and methods.
- **`__init__` & `self`**: `__init__` is the constructor that runs automatically when a new object is created; `self` refers to the specific instance being initialized or called so each object stores its own attributes (`self.balance`, `self.threshold`).
- **Class Attributes vs. Instance Attributes**: Instance attributes (`self.title`) belong to one object, whereas **class attributes** (`Book.book_count`) are defined directly on the class and shared across *all* instances.
- **`@classmethod`**: Takes `cls` (the class itself) as its first argument instead of `self`. Commonly used for **alternative constructors** like `Book.from_string("Dune|Frank Herbert|1965")` that parse input and return `cls(...)`.
- **`@staticmethod`**: A helper function grouped inside a class because it logically belongs there, but it takes neither `self` nor `cls` (e.g., `Book.is_valid_year(1965)`).

---

## RET-CP-05 Example: Encapsulating Churn Prediction Logic

In **RET-CP-05**, both our rule-based baseline and our gradient-boosted classifier follow a consistent OOP interface (`fit`, `predict_proba`, `predict`), so downstream scoring and evaluation code can swap models cleanly:

```python
from churn.models.classifiers import BaselineChurnModel, LightGBMChurnClassifier

# F-03: Rule-based baseline (recency_days > 60 and frequency_365d <= 2)
baseline = BaselineChurnModel(recency_cutoff=60, frequency_cutoff=2)
baseline_probs = baseline.predict_proba(test_snapshots)

# F-04: Trainable ML classifier with the same prediction interface
clf = LightGBMChurnClassifier(model_version="v1.0.0")
clf.fit(train_snapshots)
lgbm_probs = clf.predict_proba(test_snapshots)

# R-03 Promotion Check: top-decile precision must beat baseline by >= 10%
passed, lift = clf.meets_promotion_rule(test_snapshots, baseline)
```
