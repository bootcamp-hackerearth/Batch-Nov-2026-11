# Day 11 Notes — Custom Exceptions & Safe File Handling (W3D1 / S1-T31)

## Core Concepts

- **Custom Exceptions (`class CustomError(Exception):`)**: Subclassing `Exception` lets you give domain errors clear, meaningful names (like `DataLeakageError`) instead of generic `ValueError` or `RuntimeError`.
- **`raise`**: Explicitly triggers an exception when a rule or precondition is violated (`raise DataLeakageError("Event date is after snapshot date.")`).
- **`try / except`**: Catches specific exceptions so your program can recover gracefully, log a clear message, or clean up instead of crashing unexpectedly.
- **`with open(..., encoding="utf-8")`**: A context manager that automatically closes the file when the `with` block exits—even if an error occurs mid-write—and `encoding="utf-8"` prevents Windows encoding bugs.

---

## RET-CP-05 Business Rule Exceptions

In **RET-CP-05**, all domain rule errors inherit from `ChurnRuleError(Exception)`:

- **R-01 (`ChurnDefinitionError`)**: Raised when churn-label or active-eligibility thresholds are invalid.
- **R-02 (`DataLeakageError`)**: Raised when any feature/event timestamp is strictly after the snapshot date $D$.
- **R-03 (`ModelPromotionError`)**: Raised when an ML candidate fails to beat `BaselineChurnModel` top-decile precision by at least 10%.
- **R-06 (`GuardrailExceededError`)**: Raised when campaign offer cost exceeds the 8% cap of expected value saved.

```python
from churn.exceptions import ChurnRuleError, DataLeakageError

try:
    if event_date > snapshot_date:
        raise DataLeakageError(f"Leakage: {event_date} > {snapshot_date}")
except ChurnRuleError as exc:
    print("Blocked by RET-CP-05 rule:", exc)
```
