from flask import Blueprint

students_bp = Blueprint(
    "students",
    __name__
)


@students_bp.route("/")
def get_students():

    return {
        "message": "Students Blueprint Working"
    }