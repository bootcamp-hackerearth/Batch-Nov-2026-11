# `discount_pkg` — Day 14 Mini Package Lab

A self-contained Python package demonstrating clean `__init__.py` exports, Google-style docstrings, type hints, and `pytest` unit tests.

## Usage
```python
from practice_day14.discount_pkg import apply_loyalty_discount

final_price = apply_loyalty_discount(200.0, "Gold")  # 180.0
```

## Run Tests
```powershell
pytest practice_day14/discount_pkg/test_pricing.py -v
```
