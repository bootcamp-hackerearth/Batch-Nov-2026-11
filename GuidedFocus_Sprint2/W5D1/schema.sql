CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;
CREATE TABLE authors (
  author_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL UNIQUE
);
CREATE TABLE books (
  book_id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(200) NOT NULL,
  isbn VARCHAR(20) NOT NULL UNIQUE,
  published_year SMALLINT,
  author_id INT NOT NULL,
  CONSTRAINT fk_books_author FOREIGN KEY (author_id) REFERENCES authors(author_id),
  CONSTRAINT chk_books_year CHECK (published_year IS NULL OR published_year BETWEEN 1450 AND 2100)
);
CREATE TABLE members (
  member_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(254) NOT NULL UNIQUE,
  joined_on DATE NOT NULL
);
CREATE TABLE loans (
  loan_id INT AUTO_INCREMENT PRIMARY KEY,
  book_id INT NOT NULL,
  member_id INT NOT NULL,
  loan_date DATE NOT NULL,
  due_date DATE NOT NULL,
  returned_date DATE,
  CONSTRAINT fk_loans_book FOREIGN KEY (book_id) REFERENCES books(book_id),
  CONSTRAINT fk_loans_member FOREIGN KEY (member_id) REFERENCES members(member_id),
  CONSTRAINT chk_loan_dates CHECK (due_date >= loan_date AND (returned_date IS NULL OR returned_date >= loan_date))
);
