USE library_db;
INSERT INTO authors(name) VALUES ('Ursula Le Guin'),('Octavia Butler'),('Terry Pratchett');
INSERT INTO books(title,isbn,published_year,author_id) VALUES
('A Wizard of Earthsea','9780000000001',1968,1),('The Left Hand of Darkness','9780000000002',1969,1),
('Kindred','9780000000003',1979,2),('Parable of the Sower','9780000000004',1993,2),
('Guards! Guards!','9780000000005',1989,3),('Small Gods','9780000000006',1992,3);
INSERT INTO members(name,email,joined_on) VALUES
('Asha Rao','asha@example.test','2026-01-10'),('Ben Lee','ben@example.test','2026-02-15'),
('Cara Singh','cara@example.test','2026-03-20'),('Dev Patel','dev@example.test','2026-04-02');
INSERT INTO loans(book_id,member_id,loan_date,due_date,returned_date) VALUES
(1,1,'2026-05-01','2026-05-15','2026-05-12'),(3,1,'2026-06-01','2026-06-15',NULL),
(2,2,'2026-05-03','2026-05-17','2026-05-20'),(5,3,'2026-06-10','2026-06-24',NULL),
(4,2,'2026-06-12','2026-06-26','2026-06-22');
