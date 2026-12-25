import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from .extensions import db
from . import models  # noqa: F401
from .routes.books import books_bp, authors_bp

migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "local-dev-only")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///guided_orm.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5001"]}})
    app.register_blueprint(books_bp, url_prefix="/api/books")
    app.register_blueprint(authors_bp, url_prefix="/api/authors")

    @app.get("/")
    def hello():
        return jsonify(message="W5D4 SQLAlchemy ORM API"), 200

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(error={"message": "Resource not found"}), 404

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return jsonify(error={"message": "Internal server error"}), 500

    return app
