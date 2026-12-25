from flask import Blueprint, jsonify, request

students_bp = Blueprint("students", __name__)

@students_bp.get("/ping")
def ping():
    return jsonify(blueprint="students", status="ok"), 200

@students_bp.route("", methods=["GET", "POST"])
def students():
    if request.method == "GET":
        return jsonify(students=[]), 200
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error={"message": "JSON object required"}), 400
    return jsonify(student=body), 201