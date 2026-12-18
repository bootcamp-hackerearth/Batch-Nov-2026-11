from flask import Flask, request, jsonify
from config import Config
from model import db, Author, Book, Member

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return {"message": "Library ORM API Running"}, 200


# CREATE AUTHOR
@app.route("/authors", methods=["POST"])
def create_author():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not isinstance(data.get("name"), str) or not data["name"].strip():
        return {"error": "Author name is required"}, 400

    author = Author(name=data["name"].strip())
    db.session.add(author)
    db.session.commit()

    return {"id": author.id, "name": author.name}, 201


# GET AUTHORS
@app.route("/authors", methods=["GET"])
def get_authors():
    authors = db.session.execute(db.select(Author)).scalars().all()

    return jsonify([
        {"id": a.id, "name": a.name}
        for a in authors
    ]), 200


# CREATE BOOK
@app.route("/books", methods=["POST"])
def create_book():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not isinstance(data.get("title"), str) or not data["title"].strip():
        return {"error": "Book title is required"}, 400

    author_id = data.get("author_id")
    if type(author_id) is not int:
        return {"error": "Valid author_id is required"}, 400

    author = db.session.get(Author, author_id)

    if author is None:
        return {"error": "Author not found"}, 404

    price = data.get("price")
    if price is not None and (type(price) not in (int, float) or price < 0):
        return {"error": "Price must be non-negative"}, 400

    book = Book(
        title=data["title"].strip(),
        price=price,
        author_id=author_id
    )

    db.session.add(book)
    db.session.commit()

    return {"id": book.id, "title": book.title, "author_id": book.author_id}, 201


# GET BOOKS
@app.route("/books", methods=["GET"])
def get_books():
    books = db.session.execute(db.select(Book)).scalars().all()

    return jsonify([
        {
            "id": b.id,
            "title": b.title,
            "price": b.price,
            "author": b.author.name
        }
        for b in books
    ]), 200


# UPDATE BOOK
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    book = db.session.get(Book, book_id)

    if book is None:
        return {"error": "Book not found"}, 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not isinstance(data.get("title"), str) or not data["title"].strip():
        return {"error": "Valid title is required"}, 400

    book.title = data["title"].strip()
    db.session.commit()

    return {"id": book.id, "title": book.title}, 200


# DELETE BOOK
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = db.session.get(Book, book_id)

    if book is None:
        return {"error": "Book not found"}, 404

    db.session.delete(book)
    db.session.commit()

    return "", 204


# CREATE MEMBER
@app.route("/members", methods=["POST"])
def create_member():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not isinstance(data.get("name"), str) or not data["name"].strip():
        return {"error": "Member name is required"}, 400

    email = data.get("email")
    if email is not None and (not isinstance(email, str) or not email.strip()):
        return {"error": "Valid email is required"}, 400

    if email:
        existing = db.session.execute(
            db.select(Member).filter_by(email=email.strip())
        ).scalar_one_or_none()

        if existing:
            return {"error": "Email already exists"}, 409

    member = Member(name=data["name"].strip(), email=email.strip() if email else None)
    db.session.add(member)
    db.session.commit()

    return {"id": member.id, "name": member.name, "email": member.email}, 201


# GET MEMBERS
@app.route("/members", methods=["GET"])
def get_members():
    members = db.session.execute(db.select(Member)).scalars().all()

    return jsonify([
        {"id": m.id, "name": m.name, "email": m.email}
        for m in members
    ]), 200


if __name__ == "__main__":
    app.run(debug=True)