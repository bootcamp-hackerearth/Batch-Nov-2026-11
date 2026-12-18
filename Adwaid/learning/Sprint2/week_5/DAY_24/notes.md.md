# S2-T25: SQLAlchemy ORM Models & CRUD



---

## Step 1: What is ORM?

ORM stands for **Object Relational Mapping**.

ORM lets us interact with database tables using Python classes and objects.

### Without ORM

```sql
INSERT INTO students (name) VALUES ('Alice');
```

### With SQLAlchemy ORM

```python
student = Student(name="Alice")
db.session.add(student)
db.session.commit()
```

Both approaches can create a student record in the database.

**ORM advantage:** We can perform database operations using Python objects.

---

## Step 2: What is a Model?

A **model** is a Python class that represents a database table.

```python
from extensions import db

class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
```

| Code | Meaning |
| --- | --- |
| `class Student` | Python model |
| `db.Model` | Flask-SQLAlchemy model base |
| `__tablename__` | Database table name |
| `db.Column()` | Defines a database column |
| `db.Integer` | Integer data type |
| `db.String(100)` | String data type |
| `primary_key=True` | Unique identifier for each row |

---

## Step 3: What is CRUD?

CRUD stands for:

- **C:** Create
- **R:** Read
- **U:** Update
- **D:** Delete

These correspond to SQL `INSERT`, `SELECT`, `UPDATE`, and `DELETE` operations.

---

## Step 4: CREATE Operation

```python
student = Student(name="Alice", age=22)
db.session.add(student)
db.session.commit()
```

**Explanation:**

1. `Student(...)` creates a Python object.
2. `db.session.add()` adds that object to the session.
3. `db.session.commit()` saves the transaction to the database.

---

## Step 5: READ Operation

### Retrieve all students

```python
students = db.session.execute(
    db.select(Student)
).scalars().all()

for student in students:
    print(student.name)
```

### Retrieve one student by primary key

```python
student = db.session.get(Student, 1)

if student:
    print(student.name)
```

---

## Step 6: UPDATE Operation

```python
student = db.session.get(Student, 1)

if student:
    student.name = "Alice Updated"
    db.session.commit()
```

**Explanation:** Retrieve the student, change its name, and commit the change.

---

## Step 7: DELETE Operation

```python
student = db.session.get(Student, 1)

if student:
    db.session.delete(student)
    db.session.commit()
```

**Explanation:** Retrieve the student, mark the object for deletion, and commit.

---

## Step 8: What is a Session?

A **Session** manages database operations and transactions.

| Method | Purpose |
| --- | --- |
| `add()` | Add an object to the session |
| `execute()` | Execute a query |
| `get()` | Retrieve an object by primary key |
| `delete()` | Mark an object for deletion |
| `commit()` | Commit changes |
| `rollback()` | Undo uncommitted transaction changes |

Flask-SQLAlchemy provides `db.session`.

**Note:** Run session code inside an active Flask application context, for example inside a Flask route or `with app.app_context():`.

---

## Step 9: Database Session Error Handling

```python
try:
    student = Student(name="Bob", age=24)
    db.session.add(student)
    db.session.commit()
except Exception:
    db.session.rollback()
    raise
```

**Why rollback?** If an operation fails, rollback resets the uncommitted transaction so later work can continue safely.

---

## Step 10: RET-CP-05 Project Connection

The customer churn project has these four models:

| Model | Database Table |
| --- | --- |
| `SnapshotFeature` | `snapshot_feature` |
| `Score` | `score` |
| `JourneyAssignment` | `journey_assignment` |
| `ModelRegistry` | `model_registry` |

For example, to fetch all stored churn scores:

```python
from models.score import Score
from extensions import db

scores = db.session.execute(
    db.select(Score)
).scalars().all()
```

This uses the existing `Score` model, so it does not require changing your four model files.

---

## S2-T25 Viva Questions and Answers

### 1. What is ORM?
Object Relational Mapping. It maps Python objects to relational database tables.

### 2. Why use SQLAlchemy?
It helps Python applications interact with relational databases using models and queries.

### 3. What is a model?
A Python class representing a database table.

### 4. What is `db.session`?
An object used to manage database operations and transactions.

### 5. What does `commit()` do?
It commits transaction changes to the database.

### 6. What does `rollback()` do?
It rolls back uncommitted changes in the current transaction.

### 7. What are CRUD operations?
Create, Read, Update and Delete.

### 8. Difference between `add()` and `commit()`?
`add()` places an object in the session; `commit()` saves transaction changes.

---

## Quick Revision

```text
ORM         = Object Relational Mapping
Model       = Python class representing a table
CREATE      = db.session.add(...); db.session.commit()
READ        = db.session.execute(db.select(...))
UPDATE      = Change object attributes; db.session.commit()
DELETE      = db.session.delete(...); db.session.commit()
Transaction = Related database operations managed together
ROLLBACK    = Undo uncommitted changes
```

---

## S2-T25 Completion Checklist

- [x] ORM introduction
- [x] SQLAlchemy models
- [x] CRUD operations
- [x] Database sessions
- [x] Commit and rollback
- [x] RET-CP-05 examples
- [x] Viva questions

**Next task:** S2-T26: Perform actual SQLAlchemy CRUD operations in hands-on practice.

## Reference

- [Flask-SQLAlchemy Quick Start](https://flask-sqlalchemy.readthedocs.io/en/stable/quickstart/)
- [Flask-SQLAlchemy Modifying and Querying Data](https://flask-sqlalchemy.readthedocs.io/en/stable/queries/)
