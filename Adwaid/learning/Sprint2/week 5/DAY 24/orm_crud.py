from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# Create Flask application
app = Flask(__name__)

# Configure SQLite database for learning
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"

db = SQLAlchemy(app)


# Student Model
class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)


with app.app_context():

    # Create database table
    db.create_all()

    # CREATE
    student = Student(name="Alice", age=22)
    student1=Student(name="Bob", age=23)

    db.session.add(student)
    db.session.add(student1)
    db.session.commit()

    student_id = student.id
    student1_id = student1.id

    print("Students Created Successfully")

    # READ
    students = db.session.execute(db.select(Student)).scalars().all()

    for s in students:
        print(s.id, s.name, s.age)

    # UPDATE
    student = db.session.get(Student, student_id)

    if student:
        student.name = "Alice Updated"
        db.session.commit()

        print("Student Updated Successfully")

    # DELETE
    student = db.session.get(Student, student_id)

    if student:
        db.session.delete(student)
        db.session.commit()

        print("Student Deleted Successfully")

    # FINAL VERIFICATION
    student = db.session.get(Student, student_id)

    print("Student after deletion:", student)