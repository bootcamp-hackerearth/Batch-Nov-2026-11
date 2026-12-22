# Day 18 Notes — CRUD APIs, Validation & CORS (`W4D3`)

- **Request Validation:** Validate required fields, types, and ranges (`0 <= score <= 100`) before mutating state; return `400`/`422` with a consistent `{status, data, message}` JSON envelope.
- **Full CRUD (`day18/api/routes/students.py`):** `GET` list, `GET /<id>` (`404` if missing), `POST` (`201`), `PUT` (`200`), `PATCH` (`200`), `DELETE` (`204`).
- **JSON Error Handlers & CORS:** Register `@app.errorhandler` for `400`/`404`/`409`/`422`/`500` so Flask never leaks HTML error pages on JSON APIs; configure `Flask-CORS` for `http://localhost:5001`.
