# S2-T22 - Subqueries & Correlated Subqueries

## Introduction

Subqueries are queries written inside another SQL query.

They help solve complex problems by using the result of one query inside another query.

Subqueries are widely used in filtering, comparisons, reporting, analytics, and business intelligence.

---

# What is a Subquery?

A subquery is a query nested inside another query.

Example:

```sql
SELECT *
FROM books
WHERE price >
(
    SELECT AVG(price)
    FROM books
);
```

The inner query executes first.

Then the outer query executes.

---

# How Subqueries Work

Example:

```sql
SELECT AVG(price)
FROM books;
```

Output:

```text
700
```

Outer query becomes:

```sql
SELECT *
FROM books
WHERE price > 700;
```

Result:

```text
Books costing more than the average price.
```

---

# Types of Subqueries

1. Scalar Subquery
2. Multiple Row Subquery
3. Correlated Subquery
4. EXISTS Subquery
5. IN Subquery

---

# Scalar Subquery

Returns exactly one value.

Example:

```sql
SELECT *
FROM books
WHERE price >
(
    SELECT AVG(price)
    FROM books
);
```

AVG() returns a single value.

Therefore it is a scalar subquery.

---

# IN Subquery

Used when multiple values are returned.

Example:

```sql
SELECT *
FROM books
WHERE book_id IN
(
    SELECT book_id
    FROM loans
);
```

Meaning:

```text
Show books that have been borrowed.
```

---

# EXISTS Subquery

Checks whether records exist.

Returns:

```text
TRUE
or
FALSE
```

Example:

```sql
SELECT *
FROM members m
WHERE EXISTS
(
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
);
```

Meaning:

```text
Show members who have borrowed books.
```

---

# NOT EXISTS

Opposite of EXISTS.

Example:

```sql
SELECT *
FROM members m
WHERE NOT EXISTS
(
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
);
```

Meaning:

```text
Show members who never borrowed books.
```

---

# What is a Correlated Subquery?

A correlated subquery depends on the outer query.

It runs once for every row processed by the outer query.

---

# Example

```sql
SELECT *

FROM members m

WHERE EXISTS
(
    SELECT 1

    FROM loans l

    WHERE l.member_id = m.member_id
);
```

The inner query uses:

```sql
m.member_id
```

from the outer query.

Therefore this is a correlated subquery.

---

# Correlated Subquery Example

Find latest loan for each member.

```sql
SELECT *

FROM loans l1

WHERE issue_date =
(
    SELECT MAX(issue_date)

    FROM loans l2

    WHERE l1.member_id =
          l2.member_id
);
```

Meaning:

```text
Latest loan for every member.
```

---

# Subquery in FROM Clause

Example:

```sql
SELECT *

FROM
(
    SELECT
        author,
        COUNT(*) total_books

    FROM books

    GROUP BY author
) x;
```

Meaning:

```text
Treat query result as a temporary table.
```

---

# Subquery with Aggregate Functions

Example:

```sql
SELECT *

FROM books

WHERE price >
(
    SELECT AVG(price)
    FROM books
);
```

Purpose:

```text
Books priced above average.
```

---

# Common Operators

## IN

```sql
IN
```

Used when multiple values are returned.

---

## EXISTS

```sql
EXISTS
```

Used to check existence.

---

## ANY

```sql
ANY
```

Compare against one or more values.

---

## ALL

```sql
ALL
```

Compare against all values.

---

# Common Examples

## Members with Loans

```sql
SELECT *

FROM members

WHERE member_id IN
(
    SELECT member_id
    FROM loans
);
```

---

## Books Never Borrowed

```sql
SELECT *

FROM books

WHERE book_id NOT IN
(
    SELECT book_id
    FROM loans
);
```

---

## Most Expensive Book

```sql
SELECT *

FROM books

WHERE price =
(
    SELECT MAX(price)
    FROM books
);
```

---

# Common Table Expression (WITH)

A CTE creates a temporary named result set.

Syntax:

```sql
WITH temp AS
(
    SELECT *
    FROM books
)

SELECT *
FROM temp;
```

---

# Example

```sql
WITH author_books AS
(
    SELECT
        author,
        COUNT(*) total_books

    FROM books

    GROUP BY author
)

SELECT *

FROM author_books;
```

Benefits:

- Cleaner queries
- Easier debugging
- Better readability

---

# RET-CP-05 Usage

Subqueries can be used for:

## Active Customers

```sql
SELECT *
FROM score
WHERE customer_id IN (...)
```

---

## Campaign Eligibility

```sql
SELECT *
FROM score
WHERE churn_probability >
(
    SELECT AVG(churn_probability)
    FROM score
);
```

---

## Retention Analysis

```sql
EXISTS
NOT EXISTS
```

to identify campaign participants.

---

# Project Example

Customers above average risk.

```sql
SELECT *

FROM score

WHERE churn_probability >
(
    SELECT AVG(
        churn_probability
    )
    FROM score
);
```

Meaning:

```text
Customers with higher-than-average churn risk.
```

---

# Viva Questions

## What is a Subquery?

A query inside another query.

---

## What is a Scalar Subquery?

A subquery that returns one value.

---

## What is a Correlated Subquery?

A subquery that depends on the outer query.

---

## Difference between Subquery and Correlated Subquery?

Subquery runs once.

Correlated subquery runs for every row.

---

## What is EXISTS?

Checks if matching data exists.

---

## Difference between IN and EXISTS?

IN compares values.

EXISTS checks whether rows exist.

---

## What is a CTE?

Temporary named result created using WITH.

---

## Why use Subqueries?

To solve complex filtering and reporting requirements.

---

# Quick Revision

```text
Subquery

Query inside another query

Types

Scalar
IN
EXISTS
Correlated

Operators

IN
EXISTS
ANY
ALL

CTE

WITH

Examples

Above average price
Latest loan
Members with loans
Books never borrowed
```

---

