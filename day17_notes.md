# Day 17 Notes — Blueprints & App Factory (`W4D2`)

- **Application Factory (`create_app`):** Avoids bare global `app = Flask(__name__)` so tests and environments can instantiate isolated apps with different configs (`DevelopmentConfig`, `TestingConfig`, `ProductionConfig`).
- **Env-Backed Config:** `.env` (gitignored) + `.env.example` (committed) loaded via `python-dotenv` into `Config` subclasses (`DATABASE_URL`, `SECRET_KEY`, `CORS_ORIGINS`).
- **Blueprints:** Modularize routes per resource (`day17/app/routes/students.py` -> `/api/students`), registered inside `create_app()` with `url_prefix`.
