USE library_db;

-- ==========================================
-- QUERY 1: TOTAL BOOKS
-- ==========================================

SELECT COUNT(*) AS total_books
FROM books;

-- ==========================================
-- QUERY 2: TOTAL MEMBERS
-- ==========================================

SELECT COUNT(*) AS total_members
FROM members;

-- ==========================================
-- QUERY 3: TOTAL LOANS
-- ==========================================

SELECT COUNT(*) AS total_loans
FROM loans;

-- ==========================================
-- QUERY 4: AVERAGE BOOK PRICE
-- ==========================================

SELECT AVG(price) AS average_price
FROM books;

-- ==========================================
-- QUERY 5: MAXIMUM BOOK PRICE
-- ==========================================

SELECT MAX(price) AS max_price
FROM books;

-- ==========================================
-- QUERY 6: BOOKS GROUPED BY AUTHOR
-- ==========================================

SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author;

-- ==========================================
-- QUERY 7: AUTHORS WITH MORE THAN ONE BOOK
-- ==========================================

SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
HAVING COUNT(*) > 1;

-- ==========================================
-- QUERY 8: LOAN COUNT PER MEMBER
-- ==========================================

SELECT
    member_id,
    COUNT(*) AS loan_count
FROM loans
GROUP BY member_id;

-- ==========================================
-- QUERY 9: MEMBERS WITH MORE THAN ONE LOAN
-- ==========================================

SELECT
    member_id,
    COUNT(*) AS loan_count
FROM loans
GROUP BY member_id
HAVING COUNT(*) > 1;

-- ==========================================
-- QUERY 10: LOAN STATUS USING CASE
-- ==========================================

SELECT
    loan_id,
    CASE
        WHEN return_date IS NULL
            THEN 'ACTIVE'
        ELSE 'RETURNED'
    END AS loan_status
FROM loans;

-- ==========================================
-- BONUS QUERY: ON_TIME / OVERDUE / ACTIVE
-- ==========================================

SELECT
    loan_id,
    CASE
        WHEN return_date IS NULL
            THEN 'ACTIVE'

        WHEN return_date >
            issue_date + INTERVAL 15 DAY
            THEN 'OVERDUE'

        ELSE 'ON_TIME'
    END AS loan_status
FROM loans;