# Day 25 Notes — `Flask-Migrate`, Env Hardening & API Documentation (`W5D5`)

- **Schema Migrations (`Flask-Migrate` / Alembic):** `migrations/` tracks schema changes incrementally (`flask db init`, `flask db migrate`, `flask db upgrade`) instead of destructive `drop_all()` / `create_all()`.
- **Environment Hardening:** `DATABASE_URL` and `SECRET_KEY` are loaded via `python-dotenv` in `churn/config.py`; `.env` is listed in `.gitignore` while `.env.example` documents required keys with placeholder values.
- **API Docs & Postman:** `docs/api_readme.md` documents all 5 TDD Section 14 `/api/v1` endpoints + Viva Q&A, and `postman/ret_cp_05_sprint2.json` provides a ready-to-import Postman v2.1 collection.
