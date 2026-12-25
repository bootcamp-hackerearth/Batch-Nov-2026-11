USE library_db;
-- 1. Count books and members.
SELECT (SELECT COUNT(*) FROM books) AS books,(SELECT COUNT(*) FROM members) AS members;
-- 2. Count loans and average days held for returned loans.
SELECT COUNT(*) AS loans,AVG(DATEDIFF(returned_date,loan_date)) AS avg_days_held FROM loans;
-- 3. Count books for each author, including authors with none.
SELECT a.name,COUNT(b.book_id) book_count FROM authors a LEFT JOIN books b USING(author_id) GROUP BY a.author_id,a.name;
-- 4. Authors with at least two books (HAVING filters groups).
SELECT a.name,COUNT(*) book_count FROM authors a JOIN books b USING(author_id) GROUP BY a.author_id,a.name HAVING COUNT(*)>=2;
-- 5. Members with one or more loans.
SELECT m.name,COUNT(l.loan_id) loan_count FROM members m JOIN loans l USING(member_id) GROUP BY m.member_id,m.name HAVING COUNT(l.loan_id)>=1;
-- 6. Sum Boolean conditions to count open and returned loans.
SELECT SUM(returned_date IS NULL) open_loans,SUM(returned_date IS NOT NULL) returned_loans FROM loans;
-- 7. CASE classifies loan status using today's date.
SELECT loan_id,CASE WHEN returned_date IS NOT NULL THEN 'returned' WHEN CURRENT_DATE>due_date THEN 'overdue' ELSE 'on time' END status FROM loans;
-- 8. Average loans per member, counting members with zero.
SELECT AVG(loan_count) FROM (SELECT m.member_id,COUNT(l.loan_id) loan_count FROM members m LEFT JOIN loans l USING(member_id) GROUP BY m.member_id) counts;
-- 9. Number of loans per book, including books with none.
SELECT b.title,COUNT(l.loan_id) times_loaned FROM books b LEFT JOIN loans l USING(book_id) GROUP BY b.book_id,b.title ORDER BY times_loaned DESC;
-- 10. Authors above the average number of books per author.
SELECT a.name,COUNT(b.book_id) book_count FROM authors a LEFT JOIN books b USING(author_id) GROUP BY a.author_id,a.name HAVING COUNT(b.book_id)>(SELECT AVG(n) FROM (SELECT COUNT(*) n FROM books GROUP BY author_id) x);
