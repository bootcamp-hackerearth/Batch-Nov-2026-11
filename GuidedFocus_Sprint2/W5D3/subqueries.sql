USE library_db;
-- 1. Books with more loans than the average book, using a scalar subquery.
SELECT b.book_id,b.title,COUNT(l.loan_id) times_loaned FROM books b LEFT JOIN loans l USING(book_id) GROUP BY b.book_id,b.title HAVING COUNT(l.loan_id)>(SELECT AVG(book_count) FROM (SELECT COUNT(l2.loan_id) book_count FROM books b2 LEFT JOIN loans l2 USING(book_id) GROUP BY b2.book_id) x);
-- 2. Members with an active loan, using EXISTS.
SELECT m.member_id,m.name FROM members m WHERE EXISTS(SELECT 1 FROM loans l WHERE l.member_id=m.member_id AND l.returned_date IS NULL);
-- 3. Latest loan per member, using a correlated subquery.
SELECT m.name,l.loan_id,l.loan_date FROM members m JOIN loans l ON l.member_id=m.member_id WHERE l.loan_date=(SELECT MAX(l2.loan_date) FROM loans l2 WHERE l2.member_id=m.member_id);
-- 4. CTE report: loan totals for every member.
WITH member_loans AS (SELECT m.member_id,m.name,COUNT(l.loan_id) loan_count FROM members m LEFT JOIN loans l USING(member_id) GROUP BY m.member_id,m.name) SELECT * FROM member_loans ORDER BY loan_count DESC,name;
-- 5. CTE report: currently active loan details.
WITH active_loans AS (SELECT * FROM loans WHERE returned_date IS NULL) SELECT m.name,b.title,al.due_date FROM active_loans al JOIN members m USING(member_id) JOIN books b USING(book_id);
-- 6. Members whose loan count exceeds the per-member average.
SELECT m.name,COUNT(l.loan_id) loan_count FROM members m LEFT JOIN loans l USING(member_id) GROUP BY m.member_id,m.name HAVING COUNT(l.loan_id)>(SELECT AVG(n) FROM (SELECT COUNT(l2.loan_id) n FROM members m2 LEFT JOIN loans l2 USING(member_id) GROUP BY m2.member_id) totals);
