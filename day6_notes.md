# W2D1 – Lists, Tuples, Sets & Dictionaries (Study Notes)

## 1. Core Collection Types
- **`list` (Ordered, Mutable):** Stores sequences of items (`["CUST-01", "CUST-02"]`). Assigning `b = a` copies the **reference**, not the data; use `a.copy()` or `copy.deepcopy()` to avoid unintended mutations.
- **`tuple` (Ordered, Immutable):** Fixed records or composite keys such as `("CAMP-01", "CUST-101")` or risk-tier bounds `(0.65, 1.00)` that must not change accidentally.
- **`set` (Unordered, Unique):** Automatically deduplicates values and supports fast membership checks and set algebra (`|` union, `&` intersection, `-` difference, `^` symmetric difference).
- **`dict` (Key-Value Mapping):** Provides O(1) lookups by key (e.g., mapping `customer_id -> profile`), with safe access via `.get()`.

## 2. Practical Application in RET-CP-05
- `churn/data/customer_registry.py` uses **lists** for raw customer records, **tuples** for immutable `(campaign_id, customer_id)` enrollment keys and risk-tier ranges, **sets** to deduplicate customer cohorts and compute eligible targets (`high_risk_ids - enrolled_ids`), and **dicts** for fast customer lookup and segment counts.
