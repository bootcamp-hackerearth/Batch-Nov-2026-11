# Day 22 Notes — SQL `JOIN`s & Campaign Uplift Reporting (`W5D2`)

- **`INNER JOIN`:** Returns only rows with matching keys on both sides (`loans` -> `books` -> `members`).
- **`LEFT JOIN ... WHERE right.id IS NULL`:** Standard anti-join pattern to find unmatched records (e.g., books never borrowed, members with zero loans).
- **Self-JOIN:** Joins a table to itself using distinct aliases (`a` and `b`) to compare rows within the same table (`a.id < b.id` avoids duplicate/self pairs).
- **Multi-table Reports:** Combine 3–4 normalized tables cleanly in one query instead of N+1 queries in application code.
- **RET-CP-05 Uplift Endpoint:** `GET /api/v1/campaigns/{campaign_id}/uplift` returns `404` for unknown campaigns and computes treatment vs. control retention uplift + 95% CI.
