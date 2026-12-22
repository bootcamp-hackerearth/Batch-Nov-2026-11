# Day 16 Notes — Flask Basics & HTTP Essentials (`W4D1`)

- **HTTP Request & Response:** Request = Method + Path/Query + Headers + Body; Response = Status Line + Headers + Body. HTTP is stateless.
- **Methods & Idempotency:** `GET` (retrieve, idempotent), `POST` (create, non-idempotent), `PUT` (replace, idempotent), `PATCH` (partial update), `DELETE` (remove, idempotent).
- **Status Codes:** `200 OK`, `201 Created`, `204 No Content`, `400 Bad Request`, `404 Not Found`, `409 Conflict`, `422 Unprocessable Entity`, `500 Internal Server Error`.
- **Flask Starter (`day16/app.py`):** `flask run --debug` serves JSON endpoints via `jsonify(...)` paired with explicit status codes, tested via `day16/postman_collection.json`.
