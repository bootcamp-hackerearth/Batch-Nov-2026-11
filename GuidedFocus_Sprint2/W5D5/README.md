# W5D5 — Flask-Migrate and Guided Sprint Completion

This folder contains the migration-ready Flask ORM API, its own requirements and environment template, API notes, and an importable Postman collection.

## Migration exercise

1. From this folder, make a virtual environment and run `python -m pip install -r requirements.txt`.
2. Copy `.env.example` to `.env`. Set a local `SECRET_KEY` and a reachable MySQL `DATABASE_URL`; do not put real credentials in shared files.
3. Run `flask --app run.py db init` once.
4. Run `flask --app run.py db migrate -m "initial library models"`, inspect the generated script under `migrations/versions/`, then run `flask --app run.py db upgrade`.
5. Add a nullable column to `Book` in `app/models.py`, run `flask --app run.py db migrate -m "add book field"`, inspect the new migration, and run `flask --app run.py db upgrade` again.
6. Import `postman-W5D5.postman_collection.json` and rehearse the short demo and viva prompts in `demo_viva.md`.

Generated migration files are created locally by these commands and are intentionally not fabricated in advance; Alembic must inspect the configured database and model state.
