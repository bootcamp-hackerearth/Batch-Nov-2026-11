CREATE DATABASE IF NOT EXISTS library_db;

USE library_db;

CREATE TABLE books (

    book_id INT PRIMARY KEY AUTO_INCREMENT,

    title VARCHAR(200) NOT NULL,

    author VARCHAR(100) NOT NULL,

    isbn VARCHAR(20) UNIQUE,

    price DECIMAL(10,2),

    published_year INT
);

CREATE TABLE members (

    member_id INT PRIMARY KEY AUTO_INCREMENT,

    name VARCHAR(100) NOT NULL,

    email VARCHAR(100) UNIQUE,

    phone VARCHAR(15),

    joined_date DATE
);

CREATE TABLE loans (

    loan_id INT PRIMARY KEY AUTO_INCREMENT,

    member_id INT NOT NULL,

    book_id INT NOT NULL,

    issue_date DATE,

    return_date DATE,

    FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    FOREIGN KEY (book_id)
        REFERENCES books(book_id)
);