from flask import Blueprint
from flask import request

trainingruns_bp = Blueprint(
    "trainingruns",
    __name__
)

training_running = False


@trainingruns_bp.route("/api/v1/trainingruns",methods=["POST"])
def start_training():

    global training_running

    if training_running:
        return {
            "error": "Training already running"
        }, 409

    data = request.get_json()

    training_running = True

    return {
        "run_id": "RUN001",
        "train_end": data.get("train_end")
    }, 202