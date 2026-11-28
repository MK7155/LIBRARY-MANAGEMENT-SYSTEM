"""Book entity for the library application."""


class Book:
    """Represent one book held by the library."""

    def __init__(self, book_id, title, author, isbn, year=None,
                 available=True):
        """Create a book after validating its required fields."""
        if not all(str(value).strip() for value in
                   (book_id, title, author, isbn)):
            raise ValueError("Book ID, title, author and ISBN are required.")
        self.book_id = str(book_id).strip()
        self.title = str(title).strip()
        self.author = str(author).strip()
        self.isbn = str(isbn).strip()
        self.year = int(year) if year not in (None, "") else None
        self.available = self._to_bool(available)

    @staticmethod
    def _to_bool(value):
        """Convert CSV boolean values into Python booleans."""
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in {"true", "1", "yes"}

    def mark_borrowed(self):
        """Mark the book as unavailable."""
        if not self.available:
            raise ValueError("This book is already on loan.")
        self.available = False

    def mark_returned(self):
        """Mark the book as available."""
        if self.available:
            raise ValueError("This book is already marked as available.")
        self.available = True

    def matches(self, term):
        """Return whether a search term matches book details."""
        term = term.casefold()
        return any(term in value.casefold()
                   for value in (self.title, self.author, self.isbn))

    def to_dict(self):
        """Convert the book into a CSV-compatible dictionary."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "year": self.year if self.year is not None else "",
            "available": self.available,
        }

    @classmethod
    def from_dict(cls, row):
        """Build a Book object from a CSV row."""
        return cls(row["book_id"], row["title"], row["author"],
                   row["isbn"], row.get("year"), row.get("available", True))

    def __str__(self):
        """Return a readable book description."""
        status = "Available" if self.available else "On loan"
        return f"{self.title} by {self.author} ({status})"
