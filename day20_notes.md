# Day 20 Notes — SQL DML, Transactions & Read Endpoints (`queries.sql`, `W4D5`)

- **DML & Querying (`day20/queries.sql`):** Seed `INSERT`s, 10 `SELECT` queries (`WHERE`, `BETWEEN`, `IN`, `LIKE`, `IS NULL`, `DISTINCT`, `ORDER BY`, `LIMIT`/`OFFSET`, `JOIN`), and `START TRANSACTION` -> forced FK error -> `ROLLBACK` preserving consistency.
- **RET-CP-05 Endpoints (`churn/routes/api_v1.py`):**
  - `POST /api/v1/training-runs` (`201` on completion, `409` if already running or duplicate version).
  - `GET /api/v1/models/latest/metrics` (`404` if no active model).
  - `GET /api/v1/customers/<customer_id>/score` (`404` if unknown or inactive customer).
