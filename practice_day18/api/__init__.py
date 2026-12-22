"""Day 18: Flask application factory with /api/students CRUD, JSON error handlers & CORS."""

from __future__ import annotations

from flask import Flask, Response, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app, resources={r"/api/*": {"origins": "http://localhost:5001"}})

    from api.routes.students import students_bp

    app.register_blueprint(students_bp, url_prefix="/api/students")

    @app.errorhandler(400)
    @app.errorhandler(404)
    @app.errorhandler(409)
    @app.errorhandler(422)
    def handle_http_error(err: HTTPException) -> tuple[Response, int]:
        code = err.code or 400
        return jsonify({"status": "error", "data": None, "message": err.description}), code

    @app.errorhandler(500)
    def handle_500(err: Exception) -> tuple[Response, int]:
        return jsonify({"status": "error", "data": None, "message": "Internal server error"}), 500

    return app
