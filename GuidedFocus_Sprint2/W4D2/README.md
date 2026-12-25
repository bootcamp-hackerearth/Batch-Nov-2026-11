# W4D2 — Blueprints and the App Factory

1. Install `requirements.txt` and copy `.env.example` to `.env` for local settings.
2. Run `flask --app run.py run --port 5000`.
3. Verify `/`, `/api/students`, and `/api/students/ping` in the included Postman collection.
4. Trace `create_app`, config selection through `FLASK_CONFIG`, and the `/api/students` blueprint prefix.

Config reads `SECRET_KEY` and `DATABASE_URL` from environment variables. This day's small GET/POST endpoints are a foundation; W4D3 expands them to CRUD.