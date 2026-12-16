USE library_db;

SELECT l.loan_id, m.member_id, m.name, l.issue_date, l.return_date FROM loans l INNER JOIN members m ON l.member_id = m.member_id;

SELECT l.loan_id, b.book_id, b.title, b.author, l.issue_date FROM loans l INNER JOIN books b ON l.book_id = b.book_id;

SELECT l.loan_id, m.name AS member_name, b.title AS book_title, b.author, l.issue_date, l.return_date FROM loans l INNER JOIN members m ON l.member_id = m.member_id INNER JOIN books b ON l.book_id = b.book_id;

SELECT m.member_id, m.name FROM members m LEFT JOIN loans l ON m.member_id = l.member_id WHERE l.loan_id IS NULL;

SELECT m.member_id, m.name, l.loan_id FROM members m LEFT JOIN loans l ON m.member_id = l.member_id;

SELECT b.book_id, b.title, l.loan_id FROM loans l RIGHT JOIN books b ON l.book_id = b.book_id;

SELECT b1.title AS first_book, b2.title AS second_book, b1.author FROM books b1 INNER JOIN books b2 ON b1.author = b2.author AND b1.book_id < b2.book_id;

SELECT m.member_id, m.name, COUNT(l.loan_id) AS total_loans FROM members m LEFT JOIN loans l ON m.member_id = l.member_id GROUP BY m.member_id, m.name;

SELECT m.member_id, m.name, COUNT(l.loan_id) AS total_loans FROM members m INNER JOIN loans l ON m.member_id = l.member_id GROUP BY m.member_id, m.name HAVING COUNT(l.loan_id) > 1;

SELECT l.loan_id, m.name, b.title, CASE WHEN l.return_date IS NULL THEN 'ACTIVE' ELSE 'RETURNED' END AS loan_status FROM loans l INNER JOIN members m ON l.member_id = m.member_id INNER JOIN books b ON l.book_id = b.book_id;

SELECT l.loan_id, m.name AS member_name, b.title AS book_title, b.author, l.issue_date, l.return_date, 
CASE WHEN l.return_date IS NULL THEN 'ACTIVE' WHEN l.return_date > l.issue_date + INTERVAL 15 DAY THEN 'OVERDUE' ELSE 'ON_TIME' 
END AS loan_status FROM loans l INNER JOIN members m ON l.member_id = m.member_id 
INNER JOIN books b ON l.book_id = b.book_id ORDER BY l.loan_id;
