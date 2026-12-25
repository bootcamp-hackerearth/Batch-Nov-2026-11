# W5D4 — SQLAlchemy ORM Models and CRUD

Install this folder's requirements, create a local MySQL database named `guided_orm_db`, and set `DATABASE_URL` (example in `.env.example`). For today's quick ORM practice, run `flask --app run.py shell`, then enter `from app import db; db.create_all()`; W5D5 replaces this setup with migrations.

Start with `flask --app run.py run --port 5000`. Import `postman/W5D4.postman_collection.json`, create an author first, then exercise Book CRUD. Inspect the `Author.books` one-to-many relationship and compare the API session operations with `app/routes/books.py`.
