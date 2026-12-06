"""Guided OOP lab: Book class with class attribute, @classmethod, and @staticmethod (S1-T26)."""


class Book:
    """Represents a book with year validation and instance counting."""

    book_count: int = 0

    def __init__(self, title: str, author: str, year: int) -> None:
        self.is_valid_year(year)
        self.title = title.strip()
        self.author = author.strip()
        self.year = year
        Book.book_count += 1

    @classmethod
    def from_string(cls, raw_str: str) -> "Book":
        """Construct a Book from a 'Title|Author|Year' string."""
        parts = [part.strip() for part in raw_str.split("|")]
        if len(parts) != 3:
            raise ValueError(f"Expected 'Title|Author|Year', got: {raw_str!r}")
        title, author, year_str = parts
        return cls(title=title, author=author, year=int(year_str))

    @staticmethod
    def is_valid_year(year: int) -> bool:
        """Validate that publication year is within [1450, 2026]."""
        if not isinstance(year, int) or isinstance(year, bool) or not (1450 <= year <= 2026):
            raise ValueError(f"Invalid publication year: {year}. Must be between 1450 and 2026.")
        return True

    def __repr__(self) -> str:
        return f"Book(title={self.title!r}, author={self.author!r}, year={self.year})"


if __name__ == "__main__":
    assert Book.book_count == 0
    assert Book.is_valid_year(2026) is True

    b1 = Book("Clean Code", "Robert C. Martin", 2008)
    b2 = Book.from_string("Designing Data-Intensive Applications|Martin Kleppmann|2017")

    assert Book.book_count == 2
    assert b1.title == "Clean Code"
    assert b2.author == "Martin Kleppmann"
    assert b2.year == 2017

    try:
        Book.is_valid_year(1400)
        raise AssertionError("Expected ValueError for year 1400")
    except ValueError:
        pass

    try:
        Book.from_string("Bad|Format")
        raise AssertionError("Expected ValueError for malformed string")
    except ValueError:
        pass

    print("All Book assertions passed! Total books:", Book.book_count)
