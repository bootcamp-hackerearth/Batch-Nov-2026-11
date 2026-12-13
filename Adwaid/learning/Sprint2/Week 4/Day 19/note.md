# S2-T10 - SQL DDL (Databases, Tables & Constraints)

## Introduction

DDL stands for Data Definition Language.

DDL commands are used to create, modify and remove database structures such as databases, tables and constraints.

DDL does not work with data directly. Instead, it manages the structure of the database.

---

# What is SQL DDL?

DDL stands for:

```text
Data Definition Language
```

DDL commands:

```text
CREATE
ALTER
DROP
TRUNCATE
RENAME
```

These commands define database objects.

---

# CREATE DATABASE

Used to create a new database.

Syntax:

```sql
CREATE DATABASE database_name;
```

Example:

```sql
CREATE DATABASE churn_db;
```

Verify:

```sql
SHOW DATABASES;
```

---

# USE DATABASE

Select a database before creating tables.

Syntax:

```sql
USE database_name;
```

Example:

```sql
USE churn_db;
```

---

# CREATE TABLE

Used to create a table.

Syntax:

```sql
CREATE TABLE table_name (column_name datatype);
```

Example:

```sql
CREATE TABLE students (

    id INT,

    name VARCHAR(100)

);
```

---

# Data Types

Common MySQL Data Types

## Integer

```sql
INT
```

Example:

```sql
age INT
```

---

## Text

```sql
VARCHAR(100)
```

Example:

```sql
name VARCHAR(100)
```

---

## Decimal

```sql
DECIMAL(12,2)
```

Example:

```sql
salary DECIMAL(12,2)
```

---

## Date

```sql
DATE
```

Example:

```sql
joining_date DATE
```

---

## Boolean

```sql
BOOLEAN
```

Example:

```sql
is_active BOOLEAN
```

---

# Constraints

Constraints control how data is stored.

They ensure data integrity.

---

# PRIMARY KEY

Uniquely identifies each row.

Rules:

- Cannot be NULL
- Must be unique

Example:

```sql
CREATE TABLE students (

    id INT PRIMARY KEY,

    name VARCHAR(100)

);
```

---

# Composite Primary Key

Uses multiple columns.

Example:

```sql
PRIMARY KEY (
    customer_id,
    snapshot_date
)
```

Example from RET-CP-05:

```sql
PRIMARY KEY (
    customer_id,
    snapshot_date
)
```

---

# NOT NULL

Prevents empty values.

Example:

```sql
name VARCHAR(100) NOT NULL
```

---

# UNIQUE

Prevents duplicate values.

Example:

```sql
email VARCHAR(100) UNIQUE
```

Valid:

```text
alice@gmail.com
bob@gmail.com
```

Invalid:

```text
alice@gmail.com
alice@gmail.com
```

---

# DEFAULT

Provides a default value.

Example:

```sql
status VARCHAR(20)
DEFAULT 'ACTIVE'
```

---

# CHECK

Validates data.

Example:

```sql
age INT CHECK(age >= 18)
```

Valid:

```text
23
```

Invalid:

```text
15
```

---

# FOREIGN KEY

Creates relationships between tables.

Example:

```sql
CREATE TABLE books (

    id INT PRIMARY KEY,

    title VARCHAR(100)

);
```

```sql
CREATE TABLE loans (

    id INT PRIMARY KEY,

    book_id INT,

    FOREIGN KEY (book_id)
    REFERENCES books(id)

);
```

---

# ALTER TABLE

Used to modify table structure.

---

## Add Column

```sql
ALTER TABLE students
ADD email VARCHAR(100);
```

---

## Modify Column

```sql
ALTER TABLE students
MODIFY email VARCHAR(200);
```

---

## Drop Column

```sql
ALTER TABLE students
DROP COLUMN email;
```

---

# DROP TABLE

Removes a table permanently.

Syntax:

```sql
DROP TABLE students;
```

Warning:

```text
All data will be lost.
```

---

# TRUNCATE TABLE

Removes all rows.

Structure remains.

Syntax:

```sql
TRUNCATE TABLE students;
```

Before:

```text
100 rows
```

After:

```text
0 rows
```

Table still exists.

---

# DROP vs TRUNCATE

## DROP

```sql
DROP TABLE students;
```

Result:

```text
Table deleted
Data deleted
```

---

## TRUNCATE

```sql
TRUNCATE TABLE students;
```

Result:

```text
Data deleted
Table remains
```

---

# RET-CP-05 Tables

Current Project Tables

## snapshot_feature

```sql
customer_id
snapshot_date
recency_days
frequency_365d
monetary_365d
avg_basket_365d
share_discount_orders_90d
email_open_rate_90d
app_sessions_30d
loyality_points_balance
label_churn
```

---

## score

```sql
customer_id
score_date
churn_probability
reason_1
reason_2
reason_3
model_version
```

---

## journey_assignment

```sql
campaign_id
customer_id
group
offer_code
entered_at
retained_90d
```

---

## model_registry

```sql
model_version
trained_at
auc_test
precision_top_decile
features
file_path
```

---

# Example schema.sql

```sql
CREATE DATABASE churn_db;

USE churn_db;

CREATE TABLE snapshot_feature (

    customer_id VARCHAR(50),

    snapshot_date DATE,

    recency_days INT,

    frequency_365d INT,

    monetary_365d DECIMAL(12,2),

    avg_basket_365d DECIMAL(12,2),

    share_discount_orders_90d DECIMAL(5,4),

    email_open_rate_90d DECIMAL(5,4),

    app_sessions_30d INT,

    loyalty_points_balance INT,

    label_churn BOOLEAN,

    PRIMARY KEY (
        customer_id,
        snapshot_date
    )
);
```

---

# Viva Questions

## What is DDL?

DDL stands for Data Definition Language.

---

## What are DDL commands?

```text
CREATE
ALTER
DROP
TRUNCATE
RENAME
```

---

## What is a Primary Key?

A column used to uniquely identify each row.

---

## What is a Composite Primary Key?

A primary key formed using multiple columns.

---

## Difference between DELETE and TRUNCATE?

DELETE removes selected rows.

TRUNCATE removes all rows.

---

## Difference between DROP and TRUNCATE?

DROP removes both table and data.

TRUNCATE removes only data.

---

## What is a Foreign Key?

A column that references a primary key in another table.

---

## Why use Constraints?

To maintain data integrity and prevent invalid data.

---

# Quick Revision

```text
DDL

CREATE
ALTER
DROP
TRUNCATE

Constraints

PRIMARY KEY
FOREIGN KEY
NOT NULL
UNIQUE
CHECK
DEFAULT

Data Types

INT
VARCHAR
DATE
BOOLEAN
DECIMAL

RET-CP-05 Tables

snapshot_feature
score
journey_assignment
model_registry
```

---

# S2-T10 Completion Checklist

- [x] Understand DDL
- [x] Understand CREATE TABLE
- [x] Understand Datatypes
- [x] Understand Constraints
- [x] Understand PRIMARY KEY
- [x] Understand FOREIGN KEY
- [x] Understand ALTER TABLE
- [x] Understand DROP TABLE
- [x] Ready for S2-T11 Hands-On