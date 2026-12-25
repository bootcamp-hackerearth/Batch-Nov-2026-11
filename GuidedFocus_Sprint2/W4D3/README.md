# W4D3 — CRUD APIs, Validation, and CORS

1. Install `requirements.txt` and start with `flask --app app run --port 5000`.
2. Import `postman/W4D3.postman_collection.json` and exercise list, create, read, update, and delete.
3. Try empty name, invalid email, age outside 1–120, duplicate email, invalid JSON, and unknown IDs. Record expected `400`, `409`, and `404` responses.
4. Send `Origin: http://localhost:5001` and confirm the allowed-origin CORS header.

The data is intentionally in memory and resets on restart. All errors use JSON.
