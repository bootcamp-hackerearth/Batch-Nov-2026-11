-- W5D3 (Day 23): Subqueries (Scalar, EXISTS, Correlated) & CTEs (WITH) on library_db

USE library_db;

-- 1. Scalar Subquery: Books with more available copies than the catalog average
SELECT id, title, copies_available
FROM books
WHERE copies_available > (
    SELECT AVG(copies_available) FROM books
);

-- 2. EXISTS: Members who have at least one overdue or borrowed loan
SELECT m.id, m.name, m.email
FROM members m
WHERE EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.id
      AND l.status IN ('borrowed', 'overdue')
);

-- 3. Correlated Subquery: Latest loan per member
SELECT l.id AS loan_id, l.member_id, l.book_id, l.loaned_at, l.status
FROM loans l
WHERE l.loaned_at = (
    SELECT MAX(l2.loaned_at)
    FROM loans l2
    WHERE l2.member_id = l.member_id
);

-- 4. CTE Rewrite #1: Above-average copies using WITH
WITH avg_catalog AS (
    SELECT AVG(copies_available) AS avg_copies
    FROM books
)
SELECT b.id, b.title, b.copies_available, ROUND(a.avg_copies, 2) AS catalog_avg
FROM books b
CROSS JOIN avg_catalog a
WHERE b.copies_available > a.avg_copies;

-- 5. CTE Rewrite #2: Member loan summary using WITH
WITH member_loan_counts AS (
    SELECT member_id, COUNT(*) AS total_loans
    FROM loans
    GROUP BY member_id
)
SELECT m.id, m.name, COALESCE(mlc.total_loans, 0) AS total_loans
FROM members m
LEFT JOIN member_loan_counts mlc ON mlc.member_id = m.id
ORDER BY total_loans DESC, m.name ASC;
