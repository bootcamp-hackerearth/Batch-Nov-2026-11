# S2-T16 - SQL Aggregates & Grouping

## Introduction

SQL Aggregates and Grouping are used to summarize data and generate reports from large datasets.

Instead of viewing individual rows, aggregate functions help calculate totals, averages, minimum values, maximum values, and counts.

Grouping allows us to divide data into categories and generate summaries for each category.

---

# What are Aggregate Functions?

Aggregate functions perform calculations on multiple rows and return a single result.

Common aggregate functions:

```text
COUNT()
SUM()
AVG()
MIN()
MAX()
```

---

# COUNT()

COUNT() returns the number of rows.

Syntax:

```sql
SELECT COUNT(*)
FROM table_name;
```

Example:

```sql
SELECT COUNT(*)
FROM books;
```

Output:

```text
3
```

Meaning:

```text
There are 3 books in the table.
```

---

# SUM()

SUM() calculates the total value.

Syntax:

```sql
SELECT SUM(column_name)
FROM table_name;
```

Example:

```sql
SELECT SUM(price)
FROM books;
```

Output:

```text
2100
```

Meaning:

```text
Total price of all books.
```

---

# AVG()

AVG() calculates the average value.

Syntax:

```sql
SELECT AVG(column_name)
FROM table_name;
```

Example:

```sql
SELECT AVG(price)
FROM books;
```

Output:

```text
700
```

Meaning:

```text
Average book price.
```

---

# MIN()

MIN() returns the smallest value.

Example:

```sql
SELECT MIN(price)
FROM books;
```

Output:

```text
500
```

---

# MAX()

MAX() returns the largest value.

Example:

```sql
SELECT MAX(price)
FROM books;
```

Output:

```text
900
```

---

# GROUP BY

GROUP BY divides rows into groups and performs aggregate calculations for each group.

Syntax:

```sql
SELECT column_name,
COUNT(*)
FROM table_name
GROUP BY column_*ame;
```

---

# Example

Group bo*ks by author.

```sql
SELECT
author,
COUNT(*) AS total_books
FROM books
GROUP BY author;
```

Output:

```text
John    3
Mike    2
David   1
```

---

# Multiple Aggregate Functions

```sql
SELECT
author,
COUNT(*) AS total_books*
AVG(price) AS average_price
FROM *ooks
GROUP BY author;
```

---

# *AVING Clause

HAVING filters group*d results.

WHERE filters rows.

H*VING filters groups.

---

# Examp*e

Show authors with more than one*book.

```sql
SELECT
author,
COUNT(*) AS total_books
FROM books
GROUP BY author
HAVING COUNT(*)*> 1;
```

---

# WHERE vs HAVING

*# WHERE

Filters before grouping.
*```sql
SELECT *
FROM books
*HERE price > 500;
```

---

## HAV*NG

Filters after grouping.

```sql
SELECT
author,
COUNT(*)
FROM books
GROUP BY author
HAVING COUNT(*) > 1;
```

---

* CASE Statement

CASE works like I*-ELSE.

Used for conditional logic*in SQL.

---

# Syntax

```sql
CAS*
    WHEN condition THEN value
   *ELSE value
END
```

*--

# Example

Classify books by p*ice.

```sql
SELECT
title,
CASE

 *  WHEN price >= 800
        THEN '*xpensive'

    WHEN price >= 500
 *      THEN 'Moderate'

    ELSE 'C*