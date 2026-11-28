"""Borrowing transaction entity."""

from datetime import date, timedelta


class Borrowing:
    """Represent a book loan from issue through return."""

    LOAN_PERIOD_DAYS = 14

    def __init__(self, loan_id, book_id, member_id, borrow_date=None,
                 due_date=None, return_date=None):
        """Create a borrowing record."""
        if not all(str(value).strip() for value in
                   (loan_id, book_id, member_id)):
            raise ValueError("Loan ID, book ID and member ID are required.")
        self.loan_id = str(loan_id).strip()
        self.book_id = str(book_id).strip()
        self.member_id = str(member_id).strip()
        self.borrow_date = self._parse_date(borrow_date) or date.today()
        self.due_date = (self._parse_date(due_date)
                         or self.borrow_date + timedelta(
                             days=self.LOAN_PERIOD_DAYS))
        self.return_date = self._parse_date(return_date)

    @staticmethod
    def _parse_date(value):
        """Parse an ISO date string or return an existing date."""
        if value in (None, ""):
            return None
        if isinstance(value, date):
            return value
        return date.fromisoformat(str(value))

    @property
    def is_active(self):
        """Return true while the loan has not been returned."""
        return self.return_date is None

    def close(self, returned_on=None):
        """Record the return date for an active loan."""
        if not self.is_active:
            raise ValueError("This loan has already been returned.")
        self.return_date = returned_on or date.today()

    def is_overdue(self, on_date=None):
        """Check whether an active loan is past its due date."""
        check_date = on_date or date.today()
        return self.is_active and check_date > self.due_date

    def days_overdue(self, on_date=None):
        """Calculate the number of overdue days, or zero."""
        if not self.is_overdue(on_date):
            return 0
        return ((on_date or date.today()) - self.due_date).days

    def to_dict(self):
        """Convert the transaction into a CSV-compatible dictionary."""
        return {
            "loan_id": self.loan_id,
            "book_id": self.book_id,
            "member_id": self.member_id,
            "borrow_date": self.borrow_date.isoformat(),
            "due_date": self.due_date.isoformat(),
            "return_date": (self.return_date.isoformat()
                            if self.return_date else ""),
        }

    @classmethod
    def from_dict(cls, row):
        """Build a Borrowing object from a CSV row."""
        return cls(row["loan_id"], row["book_id"], row["member_id"],
                   row.get("borrow_date"), row.get("due_date"),
                   row.get("return_date"))

    def __str__(self):
        """Return a readable transaction description."""
        status = "Active" if self.is_active else f"Returned {self.return_date}"
        return f"Loan {self.loan_id}: {self.book_id} to {self.member_id} ({status})"
