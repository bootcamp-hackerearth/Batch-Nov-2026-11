USE library_db;

-- 1
SELECT * FROM books;

-- 2
SELECT * FROM members;

-- 3
SELECT title, author FROM books;

-- 4
SELECT * FROM books
WHERE price > 600;

-- 5
SELECT * FROM members
WHERE name LIKE 'A%';

-- 6
SELECT * FROM books
ORDER BY price DESC;

-- 7
SELECT * FROM books
LIMIT 2;

-- 8
SELECT *
FROM loans
WHERE return_date IS NULL;

-- 9
SELECT *
FROM members
ORDER BY joined_date ASC;

-- 10
SELECT *
FROM books
WHERE published_year >= 2022;