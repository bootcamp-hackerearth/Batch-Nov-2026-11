# Day 21 Notes — SQL Aggregates, `GROUP BY`, `HAVING`, and `CASE` (`W5D1`)

- **Aggregate Functions:** `COUNT(*)`, `SUM(col)`, `AVG(col)`, `MIN(col)`, `MAX(col)` collapse multiple rows into summary metrics.
- **`GROUP BY`:** Partitions rows into groups before aggregating (`SELECT status, COUNT(*) FROM loans GROUP BY status;`).
- **`WHERE` vs `HAVING`:** `WHERE` filters individual rows **before** grouping; `HAVING` filters groups **after** aggregation (e.g., `HAVING COUNT(*) > 1`).
- **`CASE WHEN ... THEN ... ELSE ... END`:** Conditional classification inside SQL queries (e.g., classifying loans as `'returned'`, `'on time'`, or `'overdue'`).
- **RET-CP-05 Campaign Endpoint:** `POST /api/v1/campaigns` validates `control_pct` within `10..50` (returning `422` otherwise) and persists deterministic `JourneyAssignment` cohorts.
