from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# Author Model
class Author(db.Model):
    __tablename__ = "authors"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    books = db.relationship("Book", back_populates="author")


# Book Model
class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    price = db.Column(db.Float)

    author_id = db.Column(
        db.Integer,
        db.ForeignKey("authors.id",ondelete="RESTRICT"),
        nullable=False
    )

    author = db.relationship("Author", back_populates="books")


# Member Model
class Member(db.Model):
    __tablename__ = "members"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True)