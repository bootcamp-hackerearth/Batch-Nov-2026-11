-- W5D1 (Day 21): SQL Aggregates, GROUP BY, HAVING, and CASE on library_db

USE library_db;

-- Q1: Total number of books in catalog and total available copies
SELECT COUNT(*) AS total_titles, SUM(copies_available) AS total_copies_available
FROM books;

-- Q2: Total, active, and inactive member counts
SELECT
    COUNT(*) AS total_members,
    SUM(CASE WHEN is_active = TRUE THEN 1 ELSE 0 END) AS active_members,
    SUM(CASE WHEN is_active = FALSE THEN 1 ELSE 0 END) AS inactive_members
FROM members;

-- Q3: Loan summary statistics (total loans, earliest due date, latest due date)
SELECT COUNT(*) AS total_loans, MIN(due_date) AS earliest_due, MAX(due_date) AS latest_due
FROM loans;

-- Q4: Average copies available and publication year span across books
SELECT ROUND(AVG(copies_available), 2) AS avg_copies, MIN(published_year) AS oldest_year, MAX(published_year) AS newest_year
FROM books;

-- Q5: Loan count grouped by status
SELECT status, COUNT(*) AS loan_count
FROM loans
GROUP BY status;

-- Q6: Loan count per member (GROUP BY member_id)
SELECT member_id, COUNT(*) AS loans_taken
FROM loans
GROUP BY member_id
ORDER BY loans_taken DESC;

-- Q7: Members with more than 1 loan (GROUP BY + HAVING)
SELECT member_id, COUNT(*) AS loans_taken
FROM loans
GROUP BY member_id
HAVING COUNT(*) > 1;

-- Q8: Books published after 2000 grouped by author with total copies >= 2
SELECT author, COUNT(*) AS titles, SUM(copies_available) AS copies
FROM books
WHERE published_year >= 2000
GROUP BY author
HAVING SUM(copies_available) >= 2;

-- Q9: Classify every loan using CASE (returned, on time, overdue)
SELECT
    id AS loan_id,
    book_id,
    member_id,
    due_date,
    returned_at,
    CASE
        WHEN returned_at IS NOT NULL THEN 'returned'
        WHEN due_date >= CURDATE() THEN 'on time'
        ELSE 'overdue'
    END AS loan_classification
FROM loans;

-- Q10: Count loans by CASE classification
SELECT
    CASE
        WHEN returned_at IS NOT NULL THEN 'returned'
        WHEN due_date >= CURDATE() THEN 'on time'
        ELSE 'overdue'
    END AS loan_classification,
    COUNT(*) AS total
FROM loans
GROUP BY loan_classification;
