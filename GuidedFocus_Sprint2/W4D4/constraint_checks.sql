USE library_db;

INSERT INTO authors(name) 
VALUES ('Constraint Check Author');

INSERT INTO authors(name) 
VALUES ('Constraint Check Author');

INSERT INTO books(title,isbn,published_year,author_id) 
VALUES ('Bad year','ISBN-CHECK-1',1200,1);

INSERT INTO books(title,isbn,published_year,author_id) 
VALUES ('Constraint Check Book','ISBN-CHECK-2',2000,1);

INSERT INTO books(title,isbn,published_year,author_id) 
VALUES ('Duplicate ISBN','ISBN-CHECK-2',2001,1);

INSERT INTO loans(book_id,member_id,loan_date,due_date) 
VALUES (1,1,'2026-05-10','2026-05-01');