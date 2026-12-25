USE library_db;
-- 1. Every loan with its member and book (INNER JOIN).
SELECT l.loan_id,m.name member,b.title book,l.loan_date,l.due_date,l.returned_date FROM loans l INNER JOIN members m USING(member_id) INNER JOIN books b USING(book_id);
-- 2. Members without loans (LEFT JOIN ... IS NULL).
SELECT m.member_id,m.name FROM members m LEFT JOIN loans l USING(member_id) WHERE l.loan_id IS NULL;
-- 3. Pairs of different books by the same author (self join).
SELECT a.name author,b1.title book_one,b2.title book_two FROM books b1 JOIN books b2 ON b1.author_id=b2.author_id AND b1.book_id<b2.book_id JOIN authors a ON a.author_id=b1.author_id;
-- 4. Four-table report: member, loan, book, and author.
SELECT m.name member,b.title book,a.name author,l.loan_date,l.due_date,l.returned_date FROM loans l JOIN members m USING(member_id) JOIN books b USING(book_id) JOIN authors a USING(author_id) ORDER BY l.loan_date;
-- 5. All books, including those never loaned.
SELECT b.title,COUNT(l.loan_id) loans FROM books b LEFT JOIN loans l USING(book_id) GROUP BY b.book_id,b.title;
-- 6. Loan totals by author; retain authors without loans.
SELECT a.name,COUNT(l.loan_id) loan_count FROM authors a JOIN books b USING(author_id) LEFT JOIN loans l USING(book_id) GROUP BY a.author_id,a.name;
