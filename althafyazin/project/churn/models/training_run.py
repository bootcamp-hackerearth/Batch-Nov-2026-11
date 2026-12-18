from datetime import datetime, timezone

from churn.extensions import db


class TrainingRunModel(db.Model):
    __tablename__ = "training_runs"

    run_id = db.Column(
        db.String(36),
        primary_key=True
    )

    train_end = db.Column(
        db.Date,
        nullable=False
    )

    valid_months = db.Column(
        db.Integer,
        nullable=False,
        default=2
    )

    test_months = db.Column(
        db.Integer,
        nullable=False,
        default=2
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="queued"
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )


class TrainingRunGuardModel(db.Model):
    __tablename__ = "training_run_guard"

    id = db.Column(
        db.Integer,
        primary_key=True
    )