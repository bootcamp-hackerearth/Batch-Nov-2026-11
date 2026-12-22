-- Day 19 (W4D4): library_db DDL with PK, FK, UNIQUE, CHECK, and Indexes

CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS members;

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(120) NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    copies_available INT NOT NULL DEFAULT 1 CHECK (copies_available >= 0)
);

CREATE TABLE members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    joined_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE loans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loaned_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    due_date DATE NOT NULL,
    returned_at DATETIME NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'borrowed' CHECK (status IN ('borrowed', 'returned', 'overdue')),
    CONSTRAINT fk_loans_book FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE RESTRICT,
    CONSTRAINT fk_loans_member FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE RESTRICT
);

CREATE INDEX idx_loans_book_id ON loans(book_id);
CREATE INDEX idx_loans_member_id ON loans(member_id);

-- =====================================================================
-- Invalid-Insert Verification Examples (commented for manual MySQL run)
-- =====================================================================
-- 1) CHECK constraint on published_year:
--    INSERT INTO books (title, author, isbn, published_year) VALUES ('Old', 'Anon', '978-0001', 1200);
--    -> ERROR 3819 (HY000): Check constraint 'books_chk_1' is violated.
--
-- 2) UNIQUE constraint on email:
--    INSERT INTO members (name, email) VALUES ('Alice', 'alice@lib.org');
--    INSERT INTO members (name, email) VALUES ('Alicia', 'alice@lib.org');
--    -> ERROR 1062 (23000): Duplicate entry 'alice@lib.org' for key 'members.email'
--
-- 3) FOREIGN KEY constraint on loans.book_id:
--    INSERT INTO loans (book_id, member_id, due_date) VALUES (9999, 1, '2026-12-31');
--    -> ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails
--
-- 4) CHECK constraint on loans.status:
--    INSERT INTO loans (book_id, member_id, due_date, status) VALUES (1, 1, '2026-12-31', 'lost');
--    -> ERROR 3819 (HY000): Check constraint 'loans_chk_1' is violated.
