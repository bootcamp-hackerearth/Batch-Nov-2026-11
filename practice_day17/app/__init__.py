"""Day 17: Refactored `app` package with create_app() factory and env-based config."""

from __future__ import annotations

from flask import Flask


def create_app(config_object: str = "config.DevelopmentConfig") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    from app.routes.students import students_bp

    app.register_blueprint(students_bp, url_prefix="/api/students")

    @app.route("/health", methods=["GET"])
    def health() -> tuple[dict[str, str], int]:
        return {"status": "ok"}, 200

    return app
