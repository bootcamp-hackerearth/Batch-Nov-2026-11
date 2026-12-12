# S2-T07 - CRUD APIs, Validation & CORS

## Introduction

CRUD APIs, Validation, and CORS are essential concepts in backend API development.

In Flask applications, APIs are commonly built around CRUD operations. Validation ensures only correct data enters the system, and CORS allows communication between applications running on different origins.

---

# What is CRUD?

CRUD stands for:

```text
C -> Create
R -> Read
U -> Update
D -> Delete
```

These are the four basic operations performed on data.

---

# CRUD Operations in REST APIs

| Operation | HTTP Method |  Example  |
|-----------|-------------|-----------|
| Create    | POST        | /students |
| Read      | GET         | /students |
| Update    | PUT         |/students/1|
| Delete    | DELETE      |/students/1|

---

# Create Operation

Used to create new data.

Example:

```http
POST /students
```

Request Body:

```json
{
    "name": "Alice"
}
```

Success Response:

```http
201 Created
```

---

# Read Operation

Used to retrieve data.

Example:

```http
GET /students
```

Response:

```json
[
    {
        "id": 1,
        "name": "Alice"
    }
]
```

Success Response:

```http
200 OK
```

---

# Update Operation

Used to update existing data.

Example:

```http
PUT /students/1
```

Request:

```json
{
    "name": "Alice Updated"
}
```

Response:

```http
200 OK
```

---

# Delete Operation

Used to remove data.

Example:

```http
DELETE /students/1
```

Response:

```http
204 No Content
```

---

# What is Validation?

Validation is the process of checking user input before storing or processing data.

Validation ensures:

- Correct data type
- Required fields are present
- Business rules are followed
- Invalid data is rejected

---

# Why Validation is Important

Without validation:

```json
{
    "name": ""
}
```

or

```json
{
    "age": -50
}
```

could enter the database.

This creates bad data and application errors.

---

# Flask Validation Example

```python
from flask import request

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
        "message": "Student created"
    }, 201
```

---

# Common Validation Rules

## Required Field

```python
if "name" not in data:
```

---

## Empty Field

```python
if not data["name"]:
```

---

## Minimum Length

```python
if len(data["name"]) < 3:
```

---

## Positive Value

```python
if age < 0:
```

---

# Validation Response Example

```json
{
    "error": "Name field required"
}
```

Status:

```http
400 Bad Request
```

---

# What is CORS?

CORS stands for:

```text
Cross-Origin Resource Sharing
```

It controls whether a frontend application can communicate with a backend running on a different origin.

---

# Why CORS Exists

Example:

Frontend:

```text
http://localhost:5001
```

Backend:

```text
http://localhost:5000
```

Browser sees them as different origins.

Without CORS:

```text
Access Blocked
```

---

# CORS Example

Install:

```bash
pip install flask-cors
```

---

Enable:

```python
from flask_cors import CORS

CORS(app)
```

Now requests from other origins are allowed.

---

# Allow Specific Origin

```python
from flask_cors import CORS

CORS(
    app,
    origins=[
        "http://localhost:5001"
    ]
)
```

This is more secure than allowing every origin.

---

# What are JSON Error Handlers?

Instead of returning plain text errors:

```text
Invalid Request
```

Return structured JSON:

```json
{
    "error": "Invalid Request"
}
```

---

# Example Error Handler

```python