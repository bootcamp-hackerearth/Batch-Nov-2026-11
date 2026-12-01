# W2D3 – Decorators & Closures (Study Notes)

## 1. Closures
- A **closure** is an inner function that remembers and accesses variables from its enclosing function scope even after the outer function has finished executing (e.g., `make_multiplier(factor)`).

## 2. Decorators & `functools.wraps`
- A **decorator** is a callable that wraps a function to add cross-cutting behavior (logging, timing, retries) without modifying the target function's core logic.
- **`@functools.wraps(func)`:** Preserves the wrapped function's `__name__`, `__doc__`, and metadata.
- **Parameterized Decorators:** Use a three-level nested function (`def retry(max_attempts): def decorator(func): def wrapper(*args, **kwargs): ...`) to accept configuration arguments.

## 3. Practical Application in RET-CP-05
- Feature engineering (`churn/features/feature_engineering.py`) and scoring pipelines can be wrapped with `@timed` and `@log_call` to monitor runtime and trace batch runs while keeping **F-01 Churn Labeling** and **F-02 Feature Computation** pure and leak-free (strictly $\le D$).
