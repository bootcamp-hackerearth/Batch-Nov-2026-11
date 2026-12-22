# Day 19 Notes — SQL DDL (`schema.sql`, `W4D4`)

- **Relational Schema (`library_db`):** `books`, `members`, and `loans` with `INT AUTO_INCREMENT PRIMARY KEY`, `UNIQUE` constraints (`isbn`, `email`), `CHECK` constraints (`published_year BETWEEN 1450 AND 2100`, `copies_available >= 0`, `status IN (...)`), and `FOREIGN KEY ... ON DELETE RESTRICT`.
- **Indexes:** Added on FK columns (`loans.book_id`, `loans.member_id`) for fast joins and referential checks.
- **SQLAlchemy Alignment:** `churn/orm_models.py` mirrors these same PK/FK/`UNIQUE`/`CHECK`/index rules for `snapshot_feature`, `model_registry`, `score`, and `journey_assignment`.
