from flask import Flask
from flask import request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

students = [
    {
        "id": 1,
        "name": "Alice"
    },
    {
        "id": 2,
        "name": "Bob"
    }
]

@app.route("/students", methods=["GET"])
def get_students():

    return students, 200

@app.route("/students", methods=["POST"])
def create_student():

    data = request.get_json()

    if not data:
        return {
            "error": "JSON data required"
        }, 400

    if "name" not in data:
        return {
            "error": "Name field required"
        }, 400

    if not data["name"]:
        return {
            "error": "Name cannot be empty"
        }, 400

    new_student = {
        "id": len(students) + 1,
        "name": data["name"]
    }

    students.append(new_student)

    return new_student, 201
@app.route("/students/<int:id>", methods=["PUT"])
def update_student(id):

    data = request.get_json()

    for student in students:

        if student["id"] == id:

            student["name"] = data["name"]

            return student, 200

    return {
        "error": "Student not found"
    }, 404
    
@app.route("/students/<int:id>", methods=["DELETE"])
def delete_student(id):

    for student in students:

        if student["id"] == id:

            students.remove(student)

            return "", 204

    return {
        "error": "Student not found"
    }, 404
    
@app.errorhandler(404)
def not_found(error):

    return {
        "error": "Resource not found"
    }, 404

if __name__ == "__main__":
    app.run(debug=True)