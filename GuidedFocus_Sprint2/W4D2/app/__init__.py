import os
from flask import Flask, jsonify
from .config import CONFIGS
from .routes.students import students_bp

def create_app(config_name=None):
    app = Flask(__name__)
    name = config_name or os.getenv("FLASK_CONFIG", "development")
    if name not in CONFIGS:
        raise ValueError(f"Unknown config: {name}")
    app.config.from_object(CONFIGS[name])
    app.register_blueprint(students_bp, url_prefix="/api/students")

    @app.get("/")
    def hello():
        return jsonify(message="W4D2 app factory is running"), 200

    return app