USE library_db;

START TRANSACTION;

INSERT INTO loans
(
    member_id,
    book_id,
    issue_date
)
VALUES
(
    3,
    3,
    CURDATE()
);

ROLLBACK;