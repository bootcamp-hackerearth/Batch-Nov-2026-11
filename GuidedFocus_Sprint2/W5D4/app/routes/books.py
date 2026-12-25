from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from ..extensions import db
from ..models import Book, Author

books_bp = Blueprint("books", __name__)
authors_bp = Blueprint("authors", __name__)


@authors_bp.post("")
def create_author():
    data = request.get_json(silent=True)
    name = data.get("name") if isinstance(data, dict) else None
    if not isinstance(name, str) or not name.strip():
        return jsonify(error={"message": "name must be a non-empty string"}), 400
    author = Author(name=name.strip())
    db.session.add(author)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error={"message": "author already exists"}), 409
    return jsonify(author={"id": author.id, "name": author.name}), 201


def serialize(book):
    return {"id": book.id, "title": book.title, "isbn": book.isbn,
            "published_year": book.published_year, "author_id": book.author_id,
            "author": book.author.name}


def validate(data):
    if not isinstance(data, dict):
        return None, "JSON object required"
    title, isbn, author_id = data.get("title"), data.get("isbn"), data.get("author_id")
    year = data.get("published_year")
    if not isinstance(title, str) or not title.strip():
        return None, "title must be a non-empty string"
    if not isinstance(isbn, str) or not isbn.strip():
        return None, "isbn must be a non-empty string"
    if not isinstance(author_id, int) or isinstance(author_id, bool):
        return None, "author_id must be an integer"
    if year is not None and (not isinstance(year, int) or isinstance(year, bool)):
        return None, "published_year must be an integer or null"
    if Author.query.get(author_id) is None:
        return None, "author_id does not exist"
    return {"title": title.strip(), "isbn": isbn.strip(), "author_id": author_id,
            "published_year": year}, None


@books_bp.get("")
def list_books():
    return jsonify(books=[serialize(book) for book in Book.query.order_by(Book.id).all()]), 200


@books_bp.post("")
def create_book():
    data, problem = validate(request.get_json(silent=True))
    if problem:
        return jsonify(error={"message": problem}), 400
    book = Book(**data)
    db.session.add(book)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error={"message": "ISBN already exists"}), 409
    return jsonify(book=serialize(book)), 201


@books_bp.get("/<int:book_id>")
def get_book(book_id):
    book = db.session.get(Book, book_id)
    if book is None:
        return jsonify(error={"message": "Book not found"}), 404
    return jsonify(book=serialize(book)), 200


@books_bp.put("/<int:book_id>")
def update_book(book_id):
    book = db.session.get(Book, book_id)
    if book is None:
        return jsonify(error={"message": "Book not found"}), 404
    data, problem = validate(request.get_json(silent=True))
    if problem:
        return jsonify(error={"message": problem}), 400
    for key, value in data.items():
        setattr(book, key, value)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error={"message": "ISBN already exists"}), 409
    return jsonify(book=serialize(book)), 200


@books_bp.delete("/<int:book_id>")
def delete_book(book_id):
    book = db.session.get(Book, book_id)
    if book is None:
        return jsonify(error={"message": "Book not found"}), 404
    db.session.delete(book)
    db.session.commit()
    return "", 204
