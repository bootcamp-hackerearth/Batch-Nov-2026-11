USE library_db;
-- 1. List books alphabetically.
SELECT book_id,title,isbn 
FROM books 
ORDER BY title;
-- 2. List all members.
SELECT member_id,name,email 
FROM members 
ORDER BY name;
-- 3. Find books published after 1980.
SELECT title,published_year 
FROM books 
WHERE published_year > 1980;
-- 4. Find open loans.
SELECT * FROM loans 
WHERE returned_date IS NULL;
-- 5. Targeted update; restore original email after practicing if desired.
UPDATE members SET email='asha.rao@example.test'
WHERE member_id=1;
-- 6. Safe targeted delete of a nonexistent ID.
DELETE FROM loans 
WHERE loan_id=-1;
-- 7. Sort books by publication year descending.
SELECT title,published_year 
FROM books ORDER BY published_year DESC;
-- 8. Find members by email domain.
SELECT name,email FROM members 
WHERE email LIKE '%@example.test';
-- 9. Count books, members, and loans.
SELECT (SELECT COUNT(*) FROM books) 
books,(SELECT COUNT(*) FROM members) 
members,(SELECT COUNT(*) FROM loans) loans;
-- 10. Loan history for member 1.
SELECT loan_id,book_id,loan_date,due_date,returned_date FROM loans 
WHERE member_id=1 ORDER BY loan_date;
-- Transaction and rollback: execute together in the same session. The forced invalid FK write errors.
START TRANSACTION;
INSERT INTO loans(book_id,member_id,loan_date,due_date) 
VALUES (1,1,'2026-07-01','2026-07-15');
SAVEPOINT after_valid_loan;
INSERT INTO loans(book_id,member_id,loan_date,due_date) 
VALUES (99999,1,'2026-07-02','2026-07-16');
-- After the expected FK error, roll back the transaction:
ROLLBACK;
SELECT * FROM loans WHERE loan_date='2026-07-01';
