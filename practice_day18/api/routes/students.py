"""Day 18: In-memory CRUD Blueprint for /api/students with field validation."""

from __future__ import annotations

from flask import Blueprint, Response, jsonify, request

students_bp = Blueprint("students", __name__)

STUDENTS: list[dict[str, object]] = [
    {"id": 1, "name": "Alice", "email": "alice@example.com", "score": 92},
    {"id": 2, "name": "Bob", "email": "bob@example.com", "score": 76},
]
_next_student_id = 3


def _validate_student(data: object, partial: bool = False) -> str | None:
    if not isinstance(data, dict):
        return "Request body must be valid JSON"
    if not partial:
        for field in ("name", "email", "score"):
            if field not in data:
                return f"{field} is required"
    if "name" in data and (not isinstance(data["name"], str) or not data["name"].strip()):
        return "name must be a non-empty string"
    if "email" in data and (
        not isinstance(data["email"], str) or "@" not in data["email"]
    ):
        return "email must be a valid email address"
    if "score" in data:
        if isinstance(data["score"], bool) or not isinstance(data["score"], int):
            return "score must be an integer"
        if not 0 <= data["score"] <= 100:
            return "score must be between 0 and 100"
    return None


@students_bp.route("", methods=["GET"])
def list_students() -> tuple[Response, int]:
    return jsonify({"status": "success", "data": STUDENTS}), 200


@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id: int) -> tuple[Response, int]:
    student = next((s for s in STUDENTS if s["id"] == student_id), None)
    if student is None:
        return jsonify({"status": "error", "data": None, "message": "Student not found"}), 404
    return jsonify({"status": "success", "data": student}), 200


@students_bp.route("", methods=["POST"])
def create_student() -> tuple[Response, int]:
    global _next_student_id
    data = request.get_json(silent=True)
    err = _validate_student(data, partial=False)
    if err:
        return jsonify({"status": "error", "data": None, "message": err}), 400
    assert isinstance(data, dict)
    student = {
        "id": _next_student_id,
        "name": data["name"].strip(),
        "email": data["email"].strip(),
        "score": data["score"],
    }
    STUDENTS.append(student)
    _next_student_id += 1
    return jsonify({"status": "success", "data": student, "message": "created"}), 201


@students_bp.route("/<int:student_id>", methods=["PUT"])
def update_student(student_id: int) -> tuple[Response, int]:
    student = next((s for s in STUDENTS if s["id"] == student_id), None)
    if student is None:
        return jsonify({"status": "error", "data": None, "message": "Student not found"}), 404
    data = request.get_json(silent=True)
    err = _validate_student(data, partial=False)
    if err:
        return jsonify({"status": "error", "data": None, "message": err}), 400
    assert isinstance(data, dict)
    student["name"] = data["name"].strip()
    student["email"] = data["email"].strip()
    student["score"] = data["score"]
    return jsonify({"status": "success", "data": student, "message": "updated"}), 200


@students_bp.route("/<int:student_id>", methods=["DELETE"])
def delete_student(student_id: int) -> tuple[str, int] | tuple[Response, int]:
    student = next((s for s in STUDENTS if s["id"] == student_id), None)
    if student is None:
        return jsonify({"status": "error", "data": None, "message": "Student not found"}), 404
    STUDENTS.remove(student)
    return "", 204
