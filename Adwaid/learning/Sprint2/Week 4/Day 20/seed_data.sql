-- Active: 1796968864696@@localhost@3306
USE library_db;

INSERT INTO books
(title, author, isbn, price, published_year)
VALUES
('Python Basics', 'John', 'ISBN001', 500, 2022),
('Flask Guide', 'Mike', 'ISBN002', 700, 2023),
('SQL Mastery', 'David', 'ISBN003', 900, 2021);

INSERT INTO members
(name, email, phone, joined_date)
VALUES
('Alice', 'alice@gmail.com', '9876543210', '2026-01-10'),
('Bob', 'bob@gmail.com', '9876543211', '2026-02-15'),
('Charlie', 'charlie@gmail.com', '9876543212', '2026-03-20');

INSERT INTO loans
(member_id, book_id, issue_date, return_date)
VALUES
(1, 1, '2026-12-01', NULL),
(2, 2, '2026-12-02', '2026-12-10');