# Library Management System

A menu-driven Python application for a small library. It manages a book
catalogue, member registrations, book loans and returns, and overdue loans.
Records are stored locally in CSV files so they remain available after the
application closes.

## Requirements

- Python 3.9 or later
- No third-party packages are required

## Project structure

```text
Library_Management_System/
├── main.py
├── book.py
├── member.py
├── borrowing.py
├── library.py
├── utils.py
├── data/
│   ├── books.csv
│   ├── members.csv
│   └── borrowings.csv
├── tests/
│   └── test_library.py
├── README.md
└── requirements.txt
```

## Installation and execution

1. Download or clone this repository.
2. Open a terminal in the project directory.
3. Run:

   ```bash
   python main.py
   ```

The application loads the CSV files from `data/`. It creates the data
directory if it does not exist. Choose option `0` to save and exit.

## Example usage

1. Choose `1` to view the sample book catalogue.
2. Choose `5` to view sample members.
3. Choose `6`, enter member ID `M001` and book ID `B001` to borrow a book.
4. The application displays a loan ID and a due date 14 days after issue.
5. Choose `7` and enter the loan ID to return the book.

The sample data is illustrative. Use fictional member details when testing.

## Key features

- Add, list, search and remove books (removal is available through the
  `Library.remove_book()` service method).
- Register, list, update and deactivate members.
- Borrow and return books.
- Enforce availability, active-member status and a three-active-loan limit.
- List active and overdue loans.
- Persist books, members and loans using CSV files.
- Handle invalid menu choices, unknown IDs, duplicate IDs and invalid data.

## Modules

- `book.py`: Book class and book-specific behaviour.
- `member.py`: Member class and member-specific behaviour.
- `borrowing.py`: Borrowing class, due dates and overdue calculations.
- `library.py`: Business rules and CSV persistence.
- `utils.py`: Reusable display helpers.
- `main.py`: Interactive command-line menu.

## Testing

Run the automated unit tests from the project root:

```bash
python -m unittest discover -s tests -v
```

The tests cover borrowing and returning, duplicate IDs, unknown members,
unavailable books, persistence and overdue-date calculations.

## Data files

CSV files are stored in `data/`. The application writes updated records when
the user selects Save or Exit. Back up this directory if the records are
important.

## Limitations and future improvements

This is a small, single-user command-line application. Future work could add
a graphical interface, database storage, authentication, fine calculations,
reservation queues, audit logs and role-based access.
