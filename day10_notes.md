# Day 10 Notes — OOP Inheritance, Polymorphism & Dunder Methods (W2D5 / S1-T28)

## Core OOP Concepts

- **Inheritance**: Lets a child class (`Developer`, `BaselineChurnModel`) reuse attributes and methods from a parent class (`Employee`, `BaseChurnModel`) without duplicating code.
- **`super()`**: Calls methods from the parent class inside a child class—most commonly `super().__init__(...)` so the parent initializes shared fields before the child sets its own.
- **Polymorphism**: Different subclasses share the same method name (e.g., `calculate_bonus()` or `predict()`), so caller code can loop over mixed objects and call the same method while each class runs its own behavior.
- **Dunder (Magic) Methods**: Special double-underscore methods that hook your class into Python's built-in syntax:
  - `__str__`: User-friendly text shown by `print(obj)` and `str(obj)`.
  - `__repr__`: Unambiguous developer representation shown in the REPL/logs (`repr(obj)`).
  - `__len__`: Enables `len(obj)` on custom container classes (like `Playlist` or `CampaignCohort`).
  - `__eq__`: Controls how `obj1 == obj2` compares two instances by value instead of memory address.

---

## RET-CP-05 Example: `BaseChurnModel` Hierarchy

In **RET-CP-05**, both our F-03 rule baseline and F-04 LightGBM classifier inherit from `BaseChurnModel`, sharing `model_version`, `top_decile_precision()`, `__str__`, and `__repr__`:

```python
from churn.models import BaseChurnModel, BaselineChurnModel, LightGBMChurnClassifier

models: list[BaseChurnModel] = [
    BaselineChurnModel(model_version="baseline-v1"),
    LightGBMChurnClassifier(model_version="lgbm-v1").fit(train_snapshots),
]

for model in models:
    preds = model.predict(test_snapshots)
    probs = model.predict_proba(test_snapshots)
    prec = model.top_decile_precision(test_snapshots, probs)
    print(f"{model} -> top-decile precision={prec:.2f}, flagged={sum(preds)}")
```
