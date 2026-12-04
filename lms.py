"""JSON-backed command-line library manager.

Run with: python lms.py
Set LIBRARY_DATA_FILE to use a different JSON file.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DATA_FILE = Path(os.environ.get("LIBRARY_DATA_FILE", "lms.json"))


class Lms:
    """Manage a collection of books with local JSON persistence."""

    def __init__(self, file_name: Path = DATA_FILE):
        self.file_name = Path(file_name)
        self.data = self._load_file()

    def _load_file(self) -> list[dict[str, Any]]:
        try:
            with self.file_name.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError:
            return []
        except json.JSONDecodeError as exc:
            raise ValueError(f"Library data is not valid JSON: {self.file_name}") from exc

        if not isinstance(data, list):
            raise ValueError("Library data must be a JSON list.")

        for book in data:
            self._validate_book(book)
        return data

    @staticmethod
    def _validate_book(book: dict[str, Any]) -> None:
        required = ("Field", "Book_name", "Author(s)", "Borrowed", "DateAdded")
        if not isinstance(book, dict) or any(key not in book for key in required):
            raise ValueError("A book record is missing required fields.")
        if not isinstance(book["Borrowed"], bool):
            raise ValueError("The Borrowed field must be true or false.")

    def save_file(self) -> None:
        temporary_path = self.file_name.with_name(self.file_name.name + ".tmp")
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump(self.data, file, indent=4, ensure_ascii=False)
            file.write("\n")
        temporary_path.replace(self.file_name)

    def add_book(self, field: str, book_name: str, author: str) -> dict[str, Any]:
        values = {
            "Field": field.strip().title(),
            "Book_name": book_name.strip(),
            "Author(s)": author.strip(),
        }
        if not all(values.values()):
            raise ValueError("Field, book title, and author are required.")

        book = {
            **values,
            "Borrowed": False,
            "DateAdded": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        self.data.append(book)
        self.save_file()
        return book

    def _get_book(self, number: int) -> dict[str, Any]:
        if isinstance(number, bool) or not isinstance(number, int):
            raise ValueError("Book number must be an integer.")
        if number < 1 or number > len(self.data):
            raise ValueError("Book number is out of range.")
        return self.data[number - 1]

    def remove_book(self, number: int) -> dict[str, Any]:
        book = self._get_book(number)
        if book["Borrowed"]:
            raise ValueError("Return the book before removing it.")
        removed = self.data.pop(number - 1)
        self.save_file()
        return removed

    def search_books(self, query: str) -> list[dict[str, Any]]:
        term = query.strip().casefold()
        if not term:
            raise ValueError("Search term cannot be empty.")
        fields = ("Field", "Book_name", "Author(s)")
        return [
            book for book in self.data
            if any(term in str(book[field]).casefold() for field in fields)
        ]

    def borrow_book(self, number: int) -> dict[str, Any]:
        book = self._get_book(number)
        if book["Borrowed"]:
            raise ValueError("This book is already borrowed.")
        book["Borrowed"] = True
        book["DateBorrowed"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.save_file()
        return book

    def return_book(self, number: int) -> dict[str, Any]:
        book = self._get_book(number)
        if not book["Borrowed"]:
            raise ValueError("This book is not currently borrowed.")
        book["Borrowed"] = False
        book.pop("DateBorrowed", None)
        self.save_file()
        return book

    def available_books(self) -> list[dict[str, Any]]:
        return [book for book in self.data if not book["Borrowed"]]

    def borrowed_books(self) -> list[dict[str, Any]]:
        return [book for book in self.data if book["Borrowed"]]


def show_books(books: list[dict[str, Any]]) -> None:
    if not books:
        print("No books found.")
        return
    for number, book in enumerate(books, start=1):
        status = "Borrowed" if book["Borrowed"] else "Available"
        print(
            f"{number}. {book['Book_name']} — {book['Author(s)']} "
            f"({book['Field']}) [{status}]"
        )


def run_cli() -> None:
    try:
        library = Lms()
    except (ValueError, OSError) as exc:
        print(f"Unable to open library data: {exc}")
        return

    actions = {
        "1": "Add a book",
        "2": "Remove a book",
        "3": "Search for a book",
        "4": "Borrow a book",
        "5": "Return a book",
        "6": "View available books",
        "7": "View borrowed books",
        "8": "Exit",
    }

    while True:
        print("\n" + "-" * 48)
        print("LIBRARY MANAGEMENT SYSTEM".center(48))
        print("-" * 48)
        for number, label in actions.items():
            print(f"{number}. {label}")

        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                library.add_book(
                    input("Field/course: "),
                    input("Book title: "),
                    input("Author(s): "),
                )
                print("Book added successfully.")

            elif choice == "2":
                show_books(library.data)
                number = int(input("Book number to remove: "))
                removed = library.remove_book(number)
                print(f"Removed: {removed['Book_name']}")

            elif choice == "3":
                results = library.search_books(input("Search title, field, or author: "))
                show_books(results)

            elif choice == "4":
                show_books(library.available_books())
                number = int(input("Book number to borrow: "))
                library.borrow_book(number)
                print("Book borrowed successfully.")

            elif choice == "5":
                show_books(library.borrowed_books())
                number = int(input("Book number to return: "))
                returned = library.return_book(number)
                print(f"Returned: {returned['Book_name']}")

            elif choice == "6":
                show_books(library.available_books())

            elif choice == "7":
                show_books(library.borrowed_books())

            elif choice == "8":
                print("Thank you for visiting. Goodbye!")
                break

            else:
                print("Choose a number from 1 to 8.")

        except (ValueError, OSError) as exc:
            print(f"Operation failed: {exc}")


if __name__ == "__main__":
    run_cli()
