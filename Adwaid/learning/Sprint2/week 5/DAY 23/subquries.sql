booksbook_idtitlepublished_yearIndexesUSE library_db;

-- Query 1: Books with price above average
SELECT * FROM books WHERE price > (SELECT AVG(price) FROM books);

-- Query 2: Most expensive book
SELECT * FROM books WHERE price = (SELECT MAX(price) FROM books);

-- Query 3: Least expensive book
SELECT * FROM books WHERE price = (SELECT MIN(price) FROM books);

-- Query 4: Members who have loans (EXISTS)
SELECT * FROM members m WHERE EXISTS (SELECT 1 FROM loans l WHERE l.member_id = m.member_id);

-- Query 5: Members without loans (NOT EXISTS)
SELECT * FROM members m WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.member_id = m.member_id);

-- Query 6: Books that have been borrowed
SELECT * FROM books WHERE book_id IN (SELECT book_id FROM loans);

-- Query 7: Books never borrowed
SELECT * FROM books WHERE book_id NOT IN (SELECT book_id FROM loans);

-- Query 8: Latest loan for each member (Correlated Subquery)
SELECT * FROM loans l1 WHERE issue_date = (SELECT MAX(issue_date) FROM loans l2 WHERE l1.member_id = l2.member_id);

-- Query 9: Loan counts using CTE
WITH loan_counts AS (SELECT member_id, COUNT(*) AS total_loans FROM loans GROUP BY member_id)
SELECT * FROM loan_counts;

-- Query 10: Authors with book count using CTE
WITH author_books AS (SELECT author, COUNT(*) AS total_books FROM books GROUP BY author)
SELECT * FROM author_books;