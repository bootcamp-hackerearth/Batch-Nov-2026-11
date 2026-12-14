# S2-T13 - SQL DML, Queries & Transactions

## Introduction

DML stands for Data Manipulation Language.

Unlike DDL, which creates and modifies database structure, DML is used to work with the actual data stored inside tables.

DML allows us to:

- Insert new records
- Read records
- Update records
- Delete records

---

# What is DML?

DML stands for:

```text
Data Manipulation Language
```

Common DML Commands:

```text
INSERT
SELECT
UPDATE
DELETE
```

These commands work with the data inside tables.

---

# INSERT Statement

Used to add new rows into a table.

Syntax:

```sql
INSERT INTO table_name
(column1, column2)
VALUES
(value1, value2);
```

Example:

```sql
INSERT INTO members
(
    name,
    email
)
VALUES
(
    'Alice',
    'alice@gmail.com'
);
```

---

# Insert Multiple Rows

```sql
INSERT INTO books
(
    title,
    author,
    price
)
VALUES
(
    'Python Basics',
    'John',
    500
),

(
    'Flask Guide',
    'Mike',
    700
);
```

---

# SELECT Statement

Used to retrieve data.

Syntax:

```sql
SELECT * FROM table_name;
```

Example:

```sql
SELECT * FROM books;
```

---

# Select Specific Columns

```sql
SELECT
title,
author
FROM books;
```

---

# WHERE Clause

Used to filter records.

Syntax:

```sql
SELECT *
FROM table_name
WHERE condition;
```

Example:

```sql
SELECT *
FROM books
WHERE price > 500;
```

---

# Comparison Operators

```text
=
!=
>
<
>=
<=
```

Example:

```sql
SELECT *
FROM members
WHERE member_id = 1;
```

---

# AND Operator

Both conditions must be true.

```sql
SELECT *
FROM books
WHERE price > 500
AND author = 'Mike';
```

---

# OR Operator

At least one condition must be true.

```sql
SELECT *
FROM books
WHERE author = 'John'
OR author = 'Mike';
```

---

# LIKE Operator

Used for pattern matching.

```sql
SELECT *
FROM members
WHERE name LIKE 'A%';
```

Result:

```text
Alice
Alex
```

---

# ORDER BY

Sort results.

Ascending:

```sql
SELECT *
FROM books
ORDER BY price ASC;
```

Descending:

```sql
SELECT *
FROM books
ORDER BY price DESC;
```

---

# LIMIT

Restricts number of rows.

Example:

```sql
SELECT *
FROM books
LIMIT 5;
```

Returns first 5 rows.

---

# UPDATE Statement

Used to modify existing records.

Syntax:

```sql
UPDATE table_name SET column = value WHERE condition;
```

Example:

```sql
UPDATE members
SET email = 'newmail@gmail.com'
WHERE member_id = 1;
```

---

# DELETE Statement

Used to remove records.

Syntax:

```sql
DELETE FROM table_name
WHERE condition;
```

Example:

```sql
DELETE FROM members
WHERE member_id = 1;
```

---

# DELETE vs TRUNCATE

DELETE:

```sql
DELETE FROM members
WHERE member_id = 1;
```

Removes selected rows.

---

TRUNCATE:

```sql
TRUNCATE TABLE members;
```

Removes all rows.

Table remains.

---

# What is a Transaction?

A transaction is a group of SQL operations executed together.

Transactions ensure:

- Consistency
- Reliability
- Data Integrity

---

# Transaction Flow

```text
BEGIN

SQL Operations

COMMIT / ROLLBACK
```

---

# COMMIT

Permanently saves changes.

Example:

```sql
START TRANSACTION;

INSERT INTO members
(
    name
)
VALUES
(
    'Alice'
);

COMMIT;
```

Result:

```text
Changes saved permanently.
```

---

# ROLLBACK

Undo changes.

Example:

```sql
START TRANSACTION;

INSERT INTO members
(
    name
)
VALUES
(
    'Alice'
);

ROLLBACK;
```

Result:

```text
Changes canceled.
```

---

# Transaction Example

Issue a book.

```sql
START TRANSACTION;

INSERT INTO loans
(member_id,book_id) VALUES (1,1);

UPDATE books
SET price = price
WHERE book_id = 1;

COMMIT;
```

---

# Failed Transaction

```sql
START TRANSACTION;

INSERT INTO loans
(
    member_id,
    book_id
)
VALUES
(
    1,
    1
);

INVALID SQL;

ROLLBACK;
```

Result:

```text
Everything undone.
```

---

# ACID Properties

## Atomicity

All operations succeed or none do.

---

## Consistency

Database remains valid.

---

## Isolation

Transactions do not interfere.

---

## Durability

Committed data remains saved.

---

# Day 20 Hands-On Focus

We will:

```text
Insert seed data
Write SELECT queries
Use WHERE clauses
Use ORDER BY
Use LIMIT
Create transactions
Perform ROLLBACK
Verify data integrity
```

---

# RET-CP-05 Usage

Project tables:

```text
snapshot_feature
score
journey_assignment
model_registry
```

Typical operations:

```sql
INSERT
SELECT
UPDATE
DELETE
```

will be performed on these tables.

---

