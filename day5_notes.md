# W1D5 – Functions, Scope & Comprehensions (Study Notes)

## 1. Functions & Docstrings
- **`def` & Type Hints:** Functions package reusable logic (`def name(arg: type) -> return_type:`) so rules are written once and tested cleanly.
- **Docstrings:** Triple-quoted summaries right under `def` explaining inputs, return values, and raised errors.

## 2. Variable Scope (`LEGB` Rule)
- **Local:** Variables defined inside a function; destroyed when the function returns.
- **Enclosing (`nonlocal`):** Outer function scope in nested functions; `nonlocal` allows an inner function to mutate an enclosing variable.
- **Global (`global`):** Module-level variables; `global` allows a function to modify module state (used sparingly compared to passing arguments).
- **Built-in:** Python built-ins like `len()`, `sum()`, and `round()`.

## 3. Comprehensions
- **List Comprehension:** `[expr for item in iterable if condition]` builds filtered/transformed lists concisely.
- **Dict / Set Comprehension:** `{k: v for ...}` and `{expr for ...}` build lookup maps and deduplicated sets in one pass.

## 4. Practical Application in RET-CP-05
- `JourneyAssignment` (`churn/journeys/journey_assignment.py`) models campaign enrollments (`campaign_id`, `customer_id`, `group`, `offer_code`, `entered_at`, `retained_90d`) and uses comprehensions and helper functions to separate `treatment` vs. `control` cohorts and compute 90-day retention rates.
