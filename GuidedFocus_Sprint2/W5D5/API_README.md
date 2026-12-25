# Guided Flask ORM API

## Setup

Install `requirements.txt`, copy `.env.example` to `.env`, and set `DATABASE_URL` to a local MySQL database. Start with `flask --app run.py run --port 5000` after applying migrations.

## Routes

| Method | Path | Success | Purpose |
|---|---|---:|---|
| POST | `/api/authors` | 201 | Create an author |
| GET | `/api/books` | 200 | List books |
| POST | `/api/books` | 201 | Create a book |
| GET | `/api/books/{id}` | 200 | Read one book |
| PUT | `/api/books/{id}` | 200 | Replace book fields |
| DELETE | `/api/books/{id}` | 204 | Delete a book |

Malformed fields return JSON `400`, duplicate values return `409`, and missing IDs return `404`. Book rows require an existing `author_id`. Author and Book use a one-to-many SQLAlchemy relationship. SQLAlchemy session changes are committed on success and rolled back after integrity errors.
