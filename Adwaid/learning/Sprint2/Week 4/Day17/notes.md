# S2-T04 - Blueprints & App Factory

## Introduction

Blueprints and App Factory are important Flask concepts used to build large, scalable, and maintainable applications.

In small Flask projects, all routes can be placed in a single file. But as projects grow, route management becomes difficult. Blueprints and App Factory solve this problem.

---

# What is a Blueprint?

A Blueprint is a Flask feature used to organize related routes into separate modules.

Without Blueprints:

```python
@app.route("/")
@app.route("/students")
@app.route("/courses")
@app.route("/teachers")
```

Everything remains inside one file.

For large projects this becomes difficult to maintain.

---

# Why Use Blueprints?

Benefits:

- Better code organization
- Easier maintenance
- Reusable route modules
- Better team collaboration
- Cleaner project structure

---

# Blueprint Example

## students.py

```python
from flask import Blueprint

students_bp = Blueprint(
    "students",
    __name__
)

@students_bp.route("/")
def get_students():
    return {
        "message": "Students Endpoint"
    }
```

---

# Registering a Blueprint

## app.py

```python
from flask import Flask

from routes.students import students_bp

app = Flask(__name__)

app.register_blueprint(
    students_bp,
    url_prefix="/api/students"
)
```

---

## Output

URL:

```text
http://127.0.0.1:5000/api/students
```

Response:

```json
{
    "message": "Students Endpoint"
}
```

---

# What is App Factory?

App Factory is a pattern where Flask applications are created inside a function instead of directly creating an app object.

---

## Normal Flask App

```python
from flask import Flask

app = Flask(__name__)
```

---

## App Factory Pattern

```python
from flask import Flask

def create_app():

    app = Flask(__name__)

    return app
```

---

# Why Use App Factory?

Benefits:

- Easier testing
- Better scalability
- Cleaner configuration management
- Supports multiple environments
- Recommended Flask architecture

---

# Project Growth Example

## Small Project

```text
project/
│
├── app.py
└── config.py
```

---

## Large Project

```text
project/
│
├── app.py
├── config.py
├── extensions.py
│
├── models/
├── routes/
├── services/
├── tests/
└── templates/
```

---

# App Factory Example

```python
from flask import Flask

def create_app():

    app = Flask(__name__)

    @app.route("/")
    def home():
        return "Hello Flask"

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
```

---

# What is extensions.py?

extensions.py is used to store reusable Flask extensions.

Example:

```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
```

---

# Why Use extensions.py?

Benefits:

- Avoids circular imports
- Shared across project modules
- Cleaner architecture
- Recommended Flask practice

---

# Example Structure Using extensions.py

## 