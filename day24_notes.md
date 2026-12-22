# Day 24 Notes — SQLAlchemy ORM CRUD & Relationships (`W5D4`)

- **ORM Models (`Author`, `Book`, `Member`):** Map Python classes to SQL tables via `db.Model`, supporting both MySQL (`mysql+pymysql://...`) and SQLite (`sqlite:///:memory:`).
- **One-to-Many Relationships:** `db.relationship(..., back_populates=...)` links `Author.books` and `Member.borrowed_books` cleanly without manual `JOIN` boilerplate.
- **Session Lifecycle:** `db.session.add()`, `db.session.commit()`, and `db.session.rollback()` on `IntegrityError` keep database state consistent across CRUD routes.
