# Day 13 Notes — Unit Testing with `pytest` (W3D3 / S1-T37)

## Core `pytest` Concepts

- **Discovery Rules (`test_*.py`, `def test_*`)**: `pytest` automatically finds any file named `test_*.py` (or `*_test.py`) and runs every function starting with `test_`.
- **`assert`**: A plain Python check (`assert result == expected`) that fails loudly with a clear diff if the condition is false.
- **`@pytest.fixture`**: A reusable starter-kit function that builds sample data or objects once; any test that takes the fixture name as a parameter receives a fresh copy automatically.
- **`@pytest.mark.parametrize`**: Runs one test function across a table of inputs and expected outputs as separate test cases—if one case fails, the remaining cases still run.
- **`pytest.raises(SomeError)`**: Verifies that bad inputs trigger the exact expected exception; the test passes only if that error is raised.

---

## RET-CP-05 Testing Example

In **RET-CP-05**, `churn/tests/` uses `@pytest.mark.parametrize` for boundary rules (like `recency_days=60` vs `61` or journey eligibility thresholds) and `pytest.raises` for rule exceptions:

```python
import pytest
from churn.exceptions import DataLeakageError
from churn.models import BaselineChurnModel

@pytest.mark.parametrize("recency,expected", [(60, 0), (61, 1)])
def test_baseline_recency_boundary(recency: int, expected: int) -> None:
    model = BaselineChurnModel()
    assert model.predict_one({"recency_days": recency, "frequency_365d": 2}) == expected

def test_leakage_raises() -> None:
    with pytest.raises(DataLeakageError):
        raise DataLeakageError("Event date is after snapshot date D")
```
