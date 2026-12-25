from flask import Flask, Blueprint, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5001"]}})
api = Blueprint("students", __name__)
students = {}
next_id = 1

def error(message, status=400):
    return jsonify(error={"message": message}), status


def validate(body):
    if not isinstance(body, dict):
        return None, "JSON object required"
    name, email, age = body.get("name"), body.get("email"), body.get("age")
    if not isinstance(name, str) or not name.strip():
        return None, "name must be a non-empty string"
    if not isinstance(email, str) or "@" not in email:
        return None, "email must contain @"
    if not isinstance(age, int) or isinstance(age, bool) or not 1 <= age <= 120:
        return None, "age must be an integer from 1 to 120"
    return {"name": name.strip(), "email": email.strip().lower(), "age": age}, None


@api.get("")
def list_students():
    return jsonify(students=list(students.values())), 200


@api.post("")
def create_student():
    global next_id
    data, problem = validate(request.get_json(silent=True))
    if problem:
        return error(problem)
    if any(row["email"] == data["email"] for row in students.values()):
        return error("email already exists", 409)
    row = {"id": next_id, **data}
    students[next_id] = row
    next_id += 1
    return jsonify(student=row), 201


@api.get("/<int:student_id>")
def read_student(student_id):
    row = students.get(student_id)
    return (jsonify(student=row), 200) if row else error("student not found", 404)


@api.put("/<int:student_id>")
def update_student(student_id):
    if student_id not in students:
        return error("student not found", 404)
    data, problem = validate(request.get_json(silent=True))
    if problem:
        return error(problem)
    if any(i != student_id and row["email"] == data["email"] for i, row in students.items()):
        return error("email already exists", 409)
    students[student_id] = {"id": student_id, **data}
    return jsonify(student=students[student_id]), 200


@api.delete("/<int:student_id>")
def delete_student(student_id):
    if students.pop(student_id, None) is None:
        return error("student not found", 404)
    return "", 204


app.register_blueprint(api, url_prefix="/api/students")