# Demo outline and viva practice

## Short demo

1. Start the Flask app and show one Postman request.
2. Create an author, create a book linked by `author_id`, list and update the book, then delete it.
3. Show one validation failure and its JSON status response.
4. Point to the model relationship and migration history; explain that schema changes are generated, reviewed, and applied with Flask-Migrate.

## Five viva prompts

1. What does the app factory configure, and why register a blueprint?
2. What do primary keys, foreign keys, UNIQUE, and CHECK constraints enforce?
3. How does a LEFT JOIN with `IS NULL` find members who have no loans?
4. Why should a multi-step database write use a transaction and rollback on failure?
5. What is the difference between creating ORM models and applying a Flask-Migrate revision?
