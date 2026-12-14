from flask import Flask, request

app = Flask(__name__)


@app.route("/")
def home():
    return "Hello Flask!"


@app.route("/students", methods=["GET"])
def get_students():

    students = [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"}
    ]

    return {"students": students}, 200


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

    return {
        "message": "Student created",
        "student": data
    }, 201


if __name__ == "__main__":
    app.run(debug=True)