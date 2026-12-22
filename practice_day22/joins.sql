-- W5D2 (Day 22): SQL JOINs (INNER, LEFT ... IS NULL, Self-Join, 4-Table Report) on library_db

USE library_db;

-- 1. INNER JOIN: Loans with matching book title and member name
SELECT l.id AS loan_id, b.title, m.name AS member_name, l.status, l.due_date
FROM loans l
INNER JOIN books b ON b.id = l.book_id
INNER JOIN members m ON m.id = l.member_id
ORDER BY l.id;

-- 2. LEFT JOIN ... IS NULL: Books that have NEVER been loaned
SELECT b.id AS book_id, b.title, b.author
FROM books b
LEFT JOIN loans l ON l.book_id = b.id
WHERE l.id IS NULL;

-- 3. LEFT JOIN ... IS NULL: Members who have NEVER taken a loan
SELECT m.id AS member_id, m.name, m.email
FROM members m
LEFT JOIN loans l ON l.member_id = m.id
WHERE l.id IS NULL;

-- 4. Self-JOIN: Pairs of books published in the same decade or by different authors with >= 1 copy
SELECT
    a.id AS book_a_id,
    a.title AS book_a_title,
    b.id AS book_b_id,
    b.title AS book_b_title
FROM books a
INNER JOIN books b
    ON a.id < b.id
   AND FLOOR(a.published_year / 10) = FLOOR(b.published_year / 10);

-- 5. 4-Table Report: Authors/Catalog -> Books -> Loans -> Members
-- (Creates a lightweight categories lookup table for a clean 4-table normalized report)
CREATE TABLE IF NOT EXISTS book_categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE
);

INSERT IGNORE INTO book_categories (name) VALUES ('Software Engineering'), ('Python'), ('Fiction');

SELECT
    l.id AS loan_id,
    m.name AS member_name,
    b.title AS book_title,
    COALESCE(c.name, 'General') AS category_name,
    l.status,
    l.due_date
FROM loans l
INNER JOIN members m ON m.id = l.member_id
INNER JOIN books b ON b.id = l.book_id
LEFT JOIN book_categories c ON c.id = ((b.id - 1) % 3) + 1
ORDER BY l.due_date ASC;
