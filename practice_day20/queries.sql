-- Day 20 (W4D5): library_db Seed Inserts, 10 SELECT Queries & Loan Transaction ROLLBACK

USE library_db;

-- 1. Seed Inserts
INSERT INTO books (title, author, isbn, published_year, copies_available) VALUES
    ('Clean Code', 'Robert C. Martin', '978-0132350884', 2008, 3),
    ('Designing Data-Intensive Applications', 'Martin Kleppmann', '978-1449373320', 2017, 2),
    ('Fluent Python', 'Luciano Ramalho', '978-1492056355', 2022, 2),
    ('1984', 'George Orwell', '978-0451524935', 1949, 1),
    ('The Pragmatic Programmer', 'David Thomas', '978-0135957059', 2019, 0);

INSERT INTO members (name, email, is_active) VALUES
    ('Ananya Nair', 'ananya@lib.org', TRUE),
    ('Rohan Menon', 'rohan@lib.org', TRUE),
    ('Meera Krishnan', 'meera@lib.org', FALSE);

INSERT INTO loans (book_id, member_id, due_date, status) VALUES
    (1, 1, '2026-12-28', 'borrowed'),
    (2, 2, '2026-12-10', 'overdue'),
    (4, 1, '2026-12-01', 'returned');

-- 2. Ten SELECT Queries
-- Q1: All available books
SELECT id, title, author, copies_available FROM books WHERE copies_available > 0;

-- Q2: Books published after 2015 sorted newest first
SELECT title, published_year FROM books WHERE published_year > 2015 ORDER BY published_year DESC;

-- Q3: Active members only
SELECT id, name, email FROM members WHERE is_active = TRUE ORDER BY name ASC;

-- Q4: Distinct loan statuses
SELECT DISTINCT status FROM loans;

-- Q5: Loans currently borrowed or overdue
SELECT id, book_id, member_id, due_date, status FROM loans WHERE status IN ('borrowed', 'overdue');

-- Q6: Books matching title pattern
SELECT id, title FROM books WHERE title LIKE '%Python%';

-- Q7: Books published between 2000 and 2020
SELECT title, published_year FROM books WHERE published_year BETWEEN 2000 AND 2020;

-- Q8: Unreturned loans (IS NULL check)
SELECT id, book_id, member_id, due_date FROM loans WHERE returned_at IS NULL;

-- Q9: Paginated books (page 1, 2 per page)
SELECT id, title, author FROM books ORDER BY id ASC LIMIT 2 OFFSET 0;

-- Q10: Active loans joined with book title and member name
SELECT l.id AS loan_id, b.title, m.name AS member_name, l.status, l.due_date
FROM loans l
JOIN books b ON b.id = l.book_id
JOIN members m ON m.id = l.member_id
ORDER BY l.due_date ASC;

-- 3. Loan Transaction with Forced Error + ROLLBACK Verification
START TRANSACTION;
    -- Step A: Decrement available copies for book_id = 1
    UPDATE books SET copies_available = copies_available - 1 WHERE id = 1;
    -- Step B: Forced error (invalid member_id = 9999 violates fk_loans_member)
    INSERT INTO loans (book_id, member_id, due_date, status) VALUES (1, 9999, '2027-01-10', 'borrowed');
ROLLBACK;

-- Confirm copies_available on book_id = 1 remained 3 after ROLLBACK:
SELECT id, title, copies_available FROM books WHERE id = 1;
