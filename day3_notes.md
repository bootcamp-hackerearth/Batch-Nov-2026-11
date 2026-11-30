# W1D3 – Python Setup, Variables & Data Types (Study Notes)

## 1. Python Environment & Execution
- **Interpreter:** Executes `.py` scripts line-by-line; REPL (`python`) lets us test expressions interactively.
- **Virtual Environments (`.venv`):** Isolate project dependencies so packages do not conflict across projects.

## 2. Core Data Types & `type()`
- **`int`:** Whole numbers (e.g., `CHURN_DAYS = 90`, `RANDOM_SEED = 42`).
- **`float`:** Decimal numbers (e.g., `SCORE_THRESHOLD = 0.65`, `CONTROL_PCT = 0.20`).
- **`str`:** Text values (e.g., `customer_id = "CUST-1001"`).
- **`bool`:** Logical flags (`True` / `False`, e.g., `is_churned = True`).
- **`type(x)`:** Inspects the runtime data type; `int()`, `float()`, `str()` cast between types.

## 3. Environment Variables (`.env`) vs. `config.py`
- **`config.py`:** Holds non-secret application constants and business thresholds used across modules.
- **`.env`:** Stores environment-specific settings or secrets (API keys, DB URLs) outside Git version control via `.gitignore`.

## 4. Practical Application in RET-CP-05
- Centralizing thresholds like `CHURN_DAYS` (days of inactivity before a customer is considered churned) and `SCORE_THRESHOLD` (minimum risk probability to trigger a retention journey) in `churn/config.py` prevents magic numbers across `features/`, `scoring/`, and `journeys/`.
