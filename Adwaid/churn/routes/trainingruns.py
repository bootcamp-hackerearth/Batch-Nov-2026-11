import subprocess
import sys
from pathlib import Path
from flask import Blueprint, request

trainingruns_bp = Blueprint("trainingruns", __name__)

training_running = False
CHURN_ROOT = Path(__file__).resolve().parent.parent


@trainingruns_bp.route("/api/v1/training-runs", methods=["POST"])
@trainingruns_bp.route("/api/v1/trainingruns", methods=["POST"])
def start_training():
    global training_running

    if training_running:
        return {"error": "Training already running"}, 409

    payload = request.get_json(silent=True) or {}
    train_end = payload.get("train_end", "2025-06-30")

    training_running = True
    try:
        script = CHURN_ROOT / "models" / "train_churn.py"
        if not script.exists():
            script = CHURN_ROOT / "train_churn.py"

        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(CHURN_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return {
                "error": "Training failed",
                "details": proc.stderr[-500:] or proc.stdout[-500:],
            }, 500

        return {
            "run_id": "RUN001",
            "status": "completed",
            "train_end": train_end,
        }, 202
    finally:
        training_running = False