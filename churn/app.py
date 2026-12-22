"""RET-CP-05 Flask Application Factory."""

from __future__ import annotations

from flask import Flask, Response, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from churn.config import CONFIG_BY_NAME, Config
from churn.extensions import db, migrate
from churn.routes.api_v1 import api_v1_bp


def _register_error_handlers(app: Flask) -> None:
    """Register consistent JSON error handlers for 400, 404, 409, 422, and 500."""

    def _error_payload(code: int, message: str) -> tuple[Response, int]:
        return jsonify({"status": "error", "data": None, "message": message}), code

    @app.errorhandler(400)
    def handle_400(err: HTTPException) -> tuple[Response, int]:
        return _error_payload(400, getattr(err, "description", "Bad Request"))

    @app.errorhandler(404)
    def handle_404(err: HTTPException) -> tuple[Response, int]:
        return _error_payload(404, getattr(err, "description", "Resource not found"))

    @app.errorhandler(409)
    def handle_409(err: HTTPException) -> tuple[Response, int]:
        return _error_payload(409, getattr(err, "description", "Conflict"))

    @app.errorhandler(422)
    def handle_422(err: HTTPException) -> tuple[Response, int]:
        return _error_payload(422, getattr(err, "description", "Unprocessable Entity"))

    @app.errorhandler(500)
    def handle_500(err: Exception) -> tuple[Response, int]:
        return _error_payload(500, "Internal server error")


def create_app(config_name: str | type[Config] | None = None) -> Flask:
    """Create and configure a Flask application instance."""
    app = Flask(__name__)

    if isinstance(config_name, type):
        app.config.from_object(config_name)
    else:
        key = (config_name or "development").strip().lower()
        app.config.from_object(CONFIG_BY_NAME.get(key, CONFIG_BY_NAME["development"]))

    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    app.register_blueprint(api_v1_bp, url_prefix="/api/v1")
    _register_error_handlers(app)

    @app.route("/health", methods=["GET"])
    def health() -> tuple[dict[str, str], int]:
        return {"status": "ok"}, 200

    return app
