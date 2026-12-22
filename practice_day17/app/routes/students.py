"""Day 17: /api/students Blueprint."""

from __future__ import annotations

from flask import Blueprint, Response, jsonify, request

students_bp = Blueprint("students", __name__)

STUDENTS: list[dict[str, object]] = [
    {"id": 1, "name": "Alice", "track": "Python"},
    {"id": 2, "name": "Bob", "track": "Flask"},
]


@students_bp.route("", methods=["GET"])
def list_students() -> tuple[Response, int]:
    track = request.args.get("track")
    results = [s for s in STUDENTS if not track or s["track"] == track]
    return jsonify({"status": "success", "data": results}), 200


@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id: int) -> tuple[Response, int]:
    student = next((s for s in STUDENTS if s["id"] == student_id), None)
    if student is None:
        return jsonify({"status": "error", "message": "Student not found"}), 404
    return jsonify({"status": "success", "data": student}), 200
