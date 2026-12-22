# Day 23 Notes — Subqueries, Correlated Queries & CTEs (`W5D3`)

- **Scalar Subquery:** Returns a single value (e.g., `AVG(copies_available)`) for comparison in `WHERE`.
- **`EXISTS`:** Short-circuits as soon as one matching child row is found—ideal for checking membership without duplicating parent rows.
- **Correlated Subquery:** Inner query references a column from the outer row (`WHERE l2.member_id = l.member_id`) to find per-group extrema (latest loan per member).
- **CTEs (`WITH name AS (...)`):** Break complex nested subqueries into readable, named building blocks.
