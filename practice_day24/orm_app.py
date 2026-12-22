"""W5D4 (Day 24): Flask + SQLAlchemy ORM CRUD lab (Author, Book, Member)."""

from __future__ import annotations

import os
from typing import Any

from flask import Flask, Response, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.exc import IntegrityError

db = SQLAlchemy()


class Author(db.Model):
    __tablename__ = "authors"

    id = db.Column(Integer, primary_key=True, autoincrement=True)
    name = db.Column(String(120), nullable=False, unique=True)
    country = db.Column(String(80), nullable=False, default="Unknown")
    books = db.relationship("Book", back_populates="author", cascade="all, delete-orphan")

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "name": self.name, "country": self.country}


class Member(db.Model):
    __tablename__ = "members"

    id = db.Column(Integer, primary_key=True, autoincrement=True)
    name = db.Column(String(120), nullable=False)
    email = db.Column(String(255), nullable=False, unique=True)
    borrowed_books = db.relationship("Book", back_populates="borrower")

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "name": self.name, "email": self.email}


class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(Integer, primary_key=True, autoincrement=True)
    title = db.Column(String(200), nullable=False)
    isbn = db.Column(String(20), nullable=False, unique=True)
    author_id = db.Column(Integer, ForeignKey("authors.id", ondelete="CASCADE"), nullable=False)
    member_id = db.Column(Integer, ForeignKey("members.id", ondelete="SET NULL"), nullable=True)

    author = db.relationship("Author", back_populates="books")
    borrower = db.relationship("Member", back_populates="borrowed_books")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "isbn": self.isbn,
            "author_id": self.author_id,
            "member_id": self.member_id,
        }


def create_orm_app(database_url: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url or os.getenv(
        "DATABASE_URL", "sqlite:///:memory:"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    @app.route("/api/authors", methods=["GET"])
    def list_authors() -> tuple[Response, int]:
        return jsonify({"data": [a.to_dict() for a in Author.query.all()]}), 200

    @app.route("/api/authors", methods=["POST"])
    def create_author() -> tuple[Response, int]:
        data = request.get_json(silent=True) or {}
        if not data.get("name"):
            return jsonify({"message": "name is required"}), 400
        author = Author(name=data["name"], country=data.get("country", "Unknown"))
        db.session.add(author)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"message": "Author already exists"}), 409
        return jsonify({"data": author.to_dict()}), 201

    @app.route("/api/members", methods=["POST"])
    def create_member() -> tuple[Response, int]:
        data = request.get_json(silent=True) or {}
        if not data.get("name") or not data.get("email"):
            return jsonify({"message": "name and email are required"}), 400
        member = Member(name=data["name"], email=data["email"])
        db.session.add(member)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"message": "Email already registered"}), 409
        return jsonify({"data": member.to_dict()}), 201

    @app.route("/api/books", methods=["GET"])
    def list_books() -> tuple[Response, int]:
        return jsonify({"data": [b.to_dict() for b in Book.query.all()]}), 200

    @app.route("/api/books", methods=["POST"])
    def create_book() -> tuple[Response, int]:
        data = request.get_json(silent=True) or {}
        for key in ("title", "isbn", "author_id"):
            if key not in data:
                return jsonify({"message": f"{key} is required"}), 400
        book = Book(
            title=data["title"],
            isbn=data["isbn"],
            author_id=data["author_id"],
            member_id=data.get("member_id"),
        )
        db.session.add(book)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"message": "Duplicate ISBN or invalid author/member"}), 400
        return jsonify({"data": book.to_dict()}), 201

    @app.route("/api/books/<int:book_id>", methods=["PUT"])
    def update_book(book_id: int) -> tuple[Response, int]:
        book = db.session.get(Book, book_id)
        if book is None:
            return jsonify({"message": "Book not found"}), 404
        data = request.get_json(silent=True) or {}
        if "title" in data:
            book.title = data["title"]
        if "member_id" in data:
            book.member_id = data["member_id"]
        db.session.commit()
        return jsonify({"data": book.to_dict()}), 200

    @app.route("/api/books/<int:book_id>", methods=["DELETE"])
    def delete_book(book_id: int) -> tuple[str, int] | tuple[Response, int]:
        book = db.session.get(Book, book_id)
        if book is None:
            return jsonify({"message": "Book not found"}), 404
        db.session.delete(book)
        db.session.commit()
        return "", 204

    return app
