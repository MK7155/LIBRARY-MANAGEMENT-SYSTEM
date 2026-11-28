"""Unit tests for core Library Management System functionality."""

import tempfile
import unittest
from datetime import date, timedelta

from library import Library
from borrowing import Borrowing


class LibraryTests(unittest.TestCase):
    """Test catalogue, member, loan and persistence behaviour."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.library = Library(self.temp_dir.name)
        self.library.add_book("B100", "Python Basics", "A. Author",
                              "9780000000001", 2024)
        self.library.register_member("M100", "Sam Reader",
                                     "sam@example.com")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_book_can_be_borrowed_and_returned(self):
        loan = self.library.borrow_book("M100", "B100")
        self.assertFalse(self.library.get_book("B100").available)
        self.library.return_book(loan.loan_id)
        self.assertTrue(self.library.get_book("B100").available)

    def test_duplicate_book_id_is_rejected(self):
        with self.assertRaises(ValueError):
            self.library.add_book("B100", "Duplicate", "Author",
                                  "9780000000002")

    def test_unknown_member_is_rejected(self):
        with self.assertRaises(KeyError):
            self.library.borrow_book("M999", "B100")

    def test_unavailable_book_cannot_be_borrowed_twice(self):
        self.library.borrow_book("M100", "B100")
        with self.assertRaises(ValueError):
            self.library.borrow_book("M100", "B100")

    def test_records_persist_after_reload(self):
        self.library.save_all()
        reloaded = Library(self.temp_dir.name)
        self.assertIn("B100", reloaded.books)
        self.assertIn("M100", reloaded.members)

    def test_overdue_calculation(self):
        yesterday = date.today() - timedelta(days=1)
        loan = Borrowing("L9999", "B100", "M100",
                         borrow_date=yesterday - timedelta(days=14),
                         due_date=yesterday)
        self.assertTrue(loan.is_overdue(date.today()))
        self.assertEqual(loan.days_overdue(date.today()), 1)


if __name__ == "__main__":
    unittest.main()
