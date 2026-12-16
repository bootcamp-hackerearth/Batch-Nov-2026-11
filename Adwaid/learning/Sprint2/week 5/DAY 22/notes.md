# S2-T19: SQL JOINs (Week 5, Day 2)

## Objective
Understand how SQL JOINs combine related rows from multiple tables, explain their uses, and apply them to the RET-CP-05 churn project.

## 1. What is a JOIN?
A **JOIN** combines information from two or more tables using a related column. For example, `loans.member_id` refers to `members.member_id`, so a JOIN can show the member's name alongside a loan.

### Sample database
These examples use the `library_db` from S2-T11:

- `books(book_id, title, author, isbn, price, published_year)`
- `members(member_id, name, email, phone, joined_date)`
- `loans(loan_id, member_id, book_id, issue_date, return_date)`

Run `USE library_db;` before the examples.

## 2. INNER JOIN
An **INNER JOIN** returns only matching rows from both tables.

```sql
SELECT l.loan_id, m.name AS member_name, b.title AS book_title
FROM loans AS l
INNER JOIN members AS m ON l.member_id = m.member_id
INNER JOIN books AS b ON l.book_id = b.book_id;
```

**Explanation:** Each loan is matched to its member and book. If a matching member or book is missing, that loan is excluded. With the foreign key constraints from S2-T11, valid loan rows must reference existing members and books.

## 3. LEFT JOIN
A **LEFT JOIN** retains *all rows from the left table* and fills unmatched right-table columns with `NULL`.

```sql
SELECT m.member_id, m.name, l.loan_id
FROM members AS m
LEFT JOIN loans AS l ON m.member_id = l.member_id;
```

**Explanation:** Every member appears, including members with no loans. Members with multiple loans can appear multiple times.

### Find members who never borrowed a book
```sql
SELECT m.member_id, m.name
FROM members AS m
LEFT JOIN loans AS l ON m.member_id = l.member_id
WHERE l.loan_id IS NULL;
```

**Explanation:** `l.loan_id IS NULL` keeps members where the join found no matching loan.

## 4. RIGHT JOIN
A **RIGHT JOIN** retains all rows in the *right table*, even where the left table has no match.

```sql
SELECT l.loan_id, b.book_id, b.title
FROM loans AS l
RIGHT JOIN books AS b ON l.book_id = b.book_id;
```

**Explanation:** Every book appears; books that have never been borrowed have a `NULL` loan ID. This can usually be rewritten as a LEFT JOIN by swapping table positions.

## 5. SELF JOIN
A **SELF JOIN** joins a table to itself using aliases.

```sql
SELECT a.title AS first_book, b.title AS second_book, a.author
FROM books AS a
JOIN books AS b
  ON a.author = b.author
 AND a.book_id < b.book_id;
```

**Explanation:** Finds pairs of *different* books written by the same author. `<` prevents a book matching itself and avoids mirrored duplicates.

## 6. Multiple-table JOIN
A JOIN can combine three or more tables:

```sql
SELECT l.loan_id, m.name, b.title, l.issue_date, l.return_date
FROM loans AS l
JOIN members AS m ON l.member_id = m.member_id
JOIN books AS b ON l.book_id = b.book_id
ORDER BY l.loan_id;
```

This uses **three tables**. Your S2-T20 task also asks for a **four-table report**. The existing `library_db` example has only `books`, `members`, and `loans`, so you must create or use a real fourth related table before building that report. Do not invent a table name and pretend it already exists.

## 7. JOIN + GROUP BY
Count loans for **every** member, including those with zero loans:

```sql
SELECT m.member_id, m.name, COUNT(l.loan_id) AS loan_count
FROM members AS m
LEFT JOIN loans AS l ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
ORDER BY loan_count DESC;
```

**Why `COUNT(l.loan_id)` instead of `COUNT(*)`?** A LEFT JOIN produces a row for a member with no loans. `COUNT(*)` would count that row as 1, while `COUNT(l.loan_id)` ignores its NULL loan ID and correctly returns 0.

## 8. Important distinctions

| JOIN | Returns |
| --- | --- |
| `INNER JOIN` | Rows that match in both tables |
| `LEFT JOIN` | All left rows, plus matching right rows |
| `RIGHT JOIN` | All right rows, plus matching left rows |
| `SELF JOIN` | Related pairs from the same table |

- `ON` specifies how rows match.
- `WHERE` filters the resulting rows.
- Table aliases such as `m`, `l`, and `b` make queries easier to read.
- Unqualified column names can be ambiguous when both tables contain the same name.
- A JOIN can multiply rows if a key matches several rows on the other side.

## 9. RET-CP-05 application
The churn project contains tables such as `score`, `snapshot_feature`, `journey_assignment`, and `model_registry`. JOINs can support reports combining risk scores with campaign assignments.

Example: Match a journey assignment to a customer's score **on an explicitly selected score date**:

```sql
SELECT j.campaign_id,
       j.customer_id,
       j.`group` AS assignment_group,
       s.score_date,
       s.churn_probability
FROM journey_assignment AS j
JOIN score AS s ON j.customer_id = s.customer_id
WHERE s.score_date = '2026-12-12';
```

**Explanation:** This reports campaign assignment alongside scores for one chosen date. Without the date condition, a customer could match several weekly score rows. The date above is an illustrative example, not a claim that the database has that day's data. `group` is quoted because it is an SQL keyword.

## 10. Viva questions

**Q1. What is a JOIN?**  
A JOIN combines related records from multiple tables.

**Q2. INNER JOIN vs LEFT JOIN?**  
INNER JOIN returns matching rows only; LEFT JOIN also keeps unmatched rows from the left table.

**Q3. Why use `IS NULL` after a LEFT JOIN?**  
To find records with no match in the joined table.

**Q4. What is a self join?**  
Joining a table to itself using two aliases, for example to find book pairs by the same author.

**Q5. What does the `ON` clause do?**  
It defines the matching condition between tables.

**Q6. Can a JOIN produce duplicate-looking rows?**  
Yes. A one-to-many relationship can produce multiple result rows for one record on the one side.

**Q7. Why do joins matter in RET-CP-05?**  
They help combine customer scores, campaign assignments and other related data for retention-analysis reports.

## 11. Quick revision
- `INNER JOIN`: matched rows only.
- `LEFT JOIN`: all left rows.
- `RIGHT JOIN`: all right rows.
- `SELF JOIN`: table joined to itself.
- `ON`: matching condition.
- `IS NULL`: useful for finding unmatched rows after an outer join.
- `JOIN + GROUP BY`: useful for per-member or per-campaign summaries.

## S2-T19 Checklist
- [x] JOIN definition and purpose
- [x] INNER JOIN, LEFT JOIN, RIGHT JOIN
- [x] SELF JOIN and multi-table JOIN
- [x] Examples with explanations
- [x] Practical RET-CP-05 example
- [x] Viva questions and quick revision

**Next task:** S2-T20 requires `joins.sql` containing loan details, members without loans, same-author book pairs, and a four-table report.
