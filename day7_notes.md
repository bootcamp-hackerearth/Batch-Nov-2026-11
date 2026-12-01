# W2D2 – Collections Module & Sorting (Study Notes)

## 1. `collections` Module
- **`Counter`:** Subclass of `dict` for fast frequency counting (e.g., character counts, word frequencies, `.most_common(10)`).
- **`defaultdict(list)`:** Automatically initializes missing keys with an empty list, eliminating `if key not in d` boilerplate when grouping records.
- **`namedtuple`:** Lightweight, immutable tuple subclass with named fields (e.g., `Player("Ada", 98)`), readable like a class with tuple memory efficiency.

## 2. Python Sorting
- **`sorted(iterable, key=..., reverse=...)`:** Returns a new sorted list without mutating the original.
- **`key=` with `lambda`, `operator.attrgetter`, `operator.itemgetter`:** Sorts complex records by attribute or dict key cleanly and quickly.

## 3. Practical Application in RET-CP-05
- `churn/reporting/uplift.py` uses `defaultdict(list)` to group `JourneyAssignment` records into `treatment` and `control` cohorts and computes **F-08 Uplift with 95% Confidence Interval** ($\Delta = p_T - p_C$ and $\Delta \pm 1.96 \times SE$).
