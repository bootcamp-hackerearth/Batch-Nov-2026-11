# W1D4 – Loops & String Handling (Study Notes)

## 1. Loops (`for` & `while`)
- **`for` loop:** Iterates over sequences (`list`, `str`, `range()`) when the number of items is known.
- **`while` loop:** Repeats as long as a condition remains `True` (ideal for input validation or guessing games).
- **`break` & `continue`:** `break` exits a loop early; `continue` skips the current iteration and moves to the next.

## 2. String Handling & Formatting
- **Cleaning methods:** `.strip()` removes outer whitespace, `.lower()` / `.upper()` / `.title()` standardize casing, `.replace()` cleans delimiters, and `.split()` / `.join()` parse or assemble text.
- **f-strings:** Format variables inline with alignment and precision (e.g., `f"${price:>8.2f}"` or `f"{prob:.2%}"`).

## 3. Data Modeling with Classes (`@dataclass`)
- Using `@dataclass` creates clean, typed models with automatic `__init__` and `__repr__` methods.
- Adding `__post_init__` lets us normalize strings (like `customer_id.strip().upper()`) and validate ranges (like `0.0 <= churn_probability <= 1.0`) right when an object is instantiated.

## 4. Practical Application in RET-CP-05
- `SnapshotFeature` (`churn/features/snapshot_feature.py`) stores cleaned, point-in-time customer metrics for model training.
- `Score` (`churn/scoring/score.py`) stores each customer's weekly churn probability, top 3 standardized reason strings, and model version.
