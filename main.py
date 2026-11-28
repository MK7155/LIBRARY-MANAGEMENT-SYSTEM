"""Command-line interface for the Library Management System."""

from library import Library
from utils import pause, print_heading


def display_menu():
    """Display the main menu."""
    print_heading("LIBRARY MANAGEMENT SYSTEM")
    print("1. List all books")
    print("2. Search books")
    print("3. Add a book")
    print("4. Register a member")
    print("5. List members")
    print("6. Borrow a book")
    print("7. Return a book")
    print("8. View active loans")
    print("9. View overdue loans")
    print("10. Save data")
    print("0. Exit")


def show_books(library):
    """Display all books in the catalogue."""
    books = library.list_books()
    if not books:
        print("No books are currently registered.")
        return
    print("\nID       TITLE                         AUTHOR               STATUS")
    print("-" * 76)
    for book in books:
        status = "Available" if book.available else "On loan"
        print(f"{book.book_id:<8} {book.title[:28]:<29} "
              f"{book.author[:20]:<21} {status}")


def show_members(library):
    """Display all registered members."""
    members = library.list_members()
    if not members:
        print("No members are currently registered.")
        return
    print("\nID       NAME                          EMAIL")
    print("-" * 70)
    for member in members:
        print(f"{member.member_id:<8} {member.name[:28]:<29} {member.email}")


def run():
    """Run the interactive application."""
    library = Library()
    print("Library data loaded.")

    while True:
        display_menu()
        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                show_books(library)
            elif choice == "2":
                term = input("Enter title, author or ISBN: ").strip()
                results = library.search_books(term)
                if results:
                    for book in results:
                        print(f"{book.book_id}: {book.title} by {book.author} "
                              f"({'available' if book.available else 'on loan'})")
                else:
                    print("No matching books found.")
            elif choice == "3":
                book_id = input("Book ID: ").strip()
                title = input("Title: ").strip()
                author = input("Author: ").strip()
                isbn = input("ISBN: ").strip()
                year_text = input("Publication year: ").strip()
                year = int(year_text) if year_text else None
                library.add_book(book_id, title, author, isbn, year)
                print("Book added successfully.")
            elif choice == "4":
                member_id = input("Member ID: ").strip()
                name = input("Full name: ").strip()
                email = input("Email: ").strip()
                library.register_member(member_id, name, email)
                print("Member registered successfully.")
            elif choice == "5":
                show_members(library)
            elif choice == "6":
                member_id = input("Member ID: ").strip()
                book_id = input("Book ID: ").strip()
                loan = library.borrow_book(member_id, book_id)
                print(f"Borrowing successful. Loan ID: {loan.loan_id}; "
                      f"due date: {loan.due_date}")
            elif choice == "7":
                loan_id = input("Loan ID: ").strip()
                loan = library.return_book(loan_id)
                print(f"Book returned successfully on {loan.return_date}.")
            elif choice == "8":
                loans = library.list_active_loans()
                if not loans:
                    print("There are no active loans.")
                for loan in loans:
                    print(f"{loan.loan_id}: book {loan.book_id}, "
                          f"member {loan.member_id}, due {loan.due_date}")
            elif choice == "9":
                loans = library.list_overdue_loans()
                if not loans:
                    print("There are no overdue loans.")
                for loan in loans:
                    print(f"{loan.loan_id}: book {loan.book_id}, "
                          f"member {loan.member_id}, due {loan.due_date}")
            elif choice == "10":
                library.save_all()
                print("All data saved.")
            elif choice == "0":
                library.save_all()
                print("Data saved. Goodbye.")
                break
            else:
                print("Invalid menu option. Please select 0–10.")
        except (ValueError, KeyError, FileNotFoundError) as error:
            print(f"Operation could not be completed: {error}")
        except Exception as error:  # Last-resort protection for the CLI.
            print(f"Unexpected error: {error}")

        pause()


if __name__ == "__main__":
    run()
