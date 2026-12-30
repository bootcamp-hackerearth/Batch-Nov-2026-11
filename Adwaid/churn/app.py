from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

LATEST_METRICS = {
    "model_version": "lightgbm_v1",
    "auc_test": 0.8162,
    "precision_top_decile": 0.692,
    "baseline": 0.5896,
    "threshold": 0.6,
    "status": "Active",
}

TRAINING_RUNS = []


@app.route("/")
@app.route("/index.html")
def index():
    return render_template("index.html")


@app.route("/models.html")
def models():
    return render_template("models.html")


@app.route("/training_runs.html")
def training_runs():
    return render_template("training_runs.html")


@app.route("/api/v1/models/latest/metrics", methods=["GET"])
def get_latest_metrics():
    return jsonify(LATEST_METRICS), 200


@app.route("/api/v1/training-runs", methods=["GET", "POST"])
def handle_training_runs():
    if request.method == "POST":
        data = request.get_json() or {}
        model_name = data.get("model_name", "").strip()
        if not model_name:
            return jsonify({"error": "model_name is required"}), 400
        run = {
            "id": len(TRAINING_RUNS) + 1,
            "model_name": model_name,
            "snapshot_date": data.get("snapshot_date"),
            "threshold": data.get("threshold", 0.6),
            "test_split": data.get("test_split", 20),
            "notes": data.get("notes", ""),
            "status": "Queued",
        }
        TRAINING_RUNS.append(run)
        return jsonify(run), 201
    return jsonify(TRAINING_RUNS), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)