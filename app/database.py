from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import sessionmaker

from .models import Base


db = SQLAlchemy(metadata=Base.metadata)
engine = None
SessionLocal = None


def init_app(app):
    global engine
    global SessionLocal

    database_url = app.config.get("DATABASE_URL")

    if not database_url:
        engine = None
        SessionLocal = None
        app.extensions["database_engine"] = None
        app.extensions["session_factory"] = None
        return

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config.setdefault("SQLALCHEMY_TRACK_MODIFICATIONS", False)
    db.init_app(app)

    with app.app_context():
        engine = db.engine

    SessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )
    app.extensions["database_engine"] = engine
    app.extensions["session_factory"] = SessionLocal


def get_engine():
    from flask import current_app

    active_engine = current_app.extensions.get("database_engine")
    if active_engine is None:
        raise RuntimeError(
            "DATABASE_URL is not configured. Set it in the environment."
        )

    return active_engine
