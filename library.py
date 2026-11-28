"""Library service layer: catalogue, members, loans and persistence."""

from pathlib import Path
import csv

from book import Book
from member import Member
from borrowing import Borrowing


class Library:
    """Coordinate library operations and CSV-based data storage."""

    def __init__(self, data_dir=None):
        """Load existing records or create an empty library."""
        self.data_dir = Path(data_dir) if data_dir else Path(__file__).parent / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.books_file = self.data_dir / "books.csv"
        self.members_file = self.data_dir / "members.csv"
        self.loans_file = self.data_dir / "borrowings.csv"
        self.books = {}
        self.members = {}
        self.borrowings = {}
        self.load_all()

    @staticmethod
    def _read_csv(path, fieldnames):
        """Read CSV rows, returning an empty list if the file is absent."""
        if not path.exists():
            return []
        with path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:
                return []
            missing = set(fieldnames) - set(reader.fieldnames)
            if missing:
                raise ValueError(
                    f"{path.name} is missing columns: {', '.join(sorted(missing))}"
                )
            return list(reader)

    @staticmethod
    def _write_csv(path, fieldnames, records):
        """Write dictionaries to a CSV file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

    def load_all(self):
        """Load books, members and borrowing records from CSV files."""
        book_fields = ["book_id", "title", "author", "isbn", "year", "available"]
        member_fields = ["member_id", "name", "email", "active"]
        loan_fields = ["loan_id", "book_id", "member_id", "borrow_date",
                       "due_date", "return_date"]

        self.books = {
            book.book_id: book for book in
            (Book.from_dict(row) for row in
             self._read_csv(self.books_file, book_fields))
        }
        self.members = {
            member.member_id: member for member in
            (Member.from_dict(row) for row in
             self._read_csv(self.members_file, member_fields))
        }
        self.borrowings = {
            loan.loan_id: loan for loan in
            (Borrowing.from_dict(row) for row in
             self._read_csv(self.loans_file, loan_fields))
        }

    def save_all(self):
        """Persist all in-memory records to their CSV files."""
        self._write_csv(self.books_file,
                        ["book_id", "title", "author", "isbn", "year",
                         "available"],
                        [book.to_dict() for book in self.books.values()])
        self._write_csv(self.members_file,
                        ["member_id", "name", "email", "active"],
                        [member.to_dict() for member in self.members.values()])
        self._write_csv(self.loans_file,
                        ["loan_id", "book_id", "member_id", "borrow_date",
                         "due_date", "return_date"],
                        [loan.to_dict() for loan in self.borrowings.values()])

    def add_book(self, book_id, title, author, isbn, year=None):
        """Add a new book, rejecting duplicate IDs."""
        if book_id in self.books:
            raise ValueError(f"Book ID '{book_id}' already exists.")
        book = Book(book_id, title, author, isbn, year)
        self.books[book.book_id] = book
        return book

    def remove_book(self, book_id):
        """Remove a book if it is not currently on loan."""
        book = self._get_book(book_id)
        if not book.available:
            raise ValueError("A borrowed book cannot be removed.")
        del self.books[book_id]
        return book

    def get_book(self, book_id):
        """Return a book by ID, raising an error if it is unknown."""
        return self._get_book(book_id)

    def _get_book(self, book_id):
        if book_id not in self.books:
            raise KeyError(f"Book ID '{book_id}' was not found.")
        return self.books[book_id]

    def list_books(self, available_only=False):
        """Return books, optionally filtering to available copies."""
        books = list(self.books.values())
        if available_only:
            books = [book for book in books if book.available]
        return sorted(books, key=lambda item: item.title.casefold())

    def search_books(self, term):
        """Search book title, author and ISBN without case sensitivity."""
        term = term.strip()
        if not term:
            raise ValueError("Enter a search term.")
        return [book for book in self.list_books() if book.matches(term)]

    def register_member(self, member_id, name, email):
        """Register a new member, rejecting duplicate IDs."""
        if member_id in self.members:
            raise ValueError(f"Member ID '{member_id}' already exists.")
        member = Member(member_id, name, email)
        self.members[member.member_id] = member
        return member

    def update_member(self, member_id, name=None, email=None):
        """Update a registered member's contact details."""
        member = self._get_member(member_id)
        member.update_contact(name, email)
        return member

    def deactivate_member(self, member_id):
        """Deactivate a member who has no active loans."""
        member = self._get_member(member_id)
        if any(loan.member_id == member_id and loan.is_active
               for loan in self.borrowings.values()):
            raise ValueError("Member has active loans and cannot be deactivated.")
        member.deactivate()
        return member

    def list_members(self, active_only=False):
        """Return registered members."""
        members = list(self.members.values())
        if active_only:
            members = [member for member in members if member.active]
        return sorted(members, key=lambda item: item.name.casefold())

    def _get_member(self, member_id):
        if member_id not in self.members:
            raise KeyError(f"Member ID '{member_id}' was not found.")
        return self.members[member_id]

    def borrow_book(self, member_id, book_id):
        """Issue an available book to an active member."""
        member = self._get_member(member_id)
        book = self._get_book(book_id)
        if not member.active:
            raise ValueError("Inactive members cannot borrow books.")
        if not book.available:
            raise ValueError("This book is currently unavailable.")
        active_count = sum(
            loan.member_id == member_id and loan.is_active
            for loan in self.borrowings.values()
        )
        if active_count >= 3:
            raise ValueError("A member cannot hold more than three active loans.")
        loan_id = self._next_loan_id()
        loan = Borrowing(loan_id, book_id, member_id)
        book.mark_borrowed()
        self.borrowings[loan.loan_id] = loan
        return loan

    def return_book(self, loan_id):
        """Close an active loan and make its book available again."""
        if loan_id not in self.borrowings:
            raise KeyError(f"Loan ID '{loan_id}' was not found.")
        loan = self.borrowings[loan_id]
        loan.close()
        self._get_book(loan.book_id).mark_returned()
        return loan

    def _next_loan_id(self):
        """Generate the next unused sequential loan identifier."""
        number = 1
        while f"L{number:04d}" in self.borrowings:
            number += 1
        return f"L{number:04d}"

    def list_active_loans(self):
        """Return all loans that have not yet been returned."""
        return [loan for loan in self.borrowings.values() if loan.is_active]

    def list_overdue_loans(self, on_date=None):
        """Return active loans that are overdue on the supplied date."""
        return [loan for loan in self.borrowings.values()
                if loan.is_overdue(on_date)]
