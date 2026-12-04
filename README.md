# Library Management System

A Python command-line application for managing a small book collection using JSON file persistence.

## Features
The current implementation supports:
- Adding books with field, title, author, and date-added details.
- Removing a book from the collection.
- Viewing book records.
- Marking books as borrowed or returned.
- Listing availability and borrowed-book records.
- Saving records to a local JSON file.

## Technologies
- Python
- JSON
- datetime

## Requirements
- Python 3.10 or later recommended.

## Run
    python lms.py

The application reads and writes its data in `lms.json` in the working directory.

## Data storage
The JSON file is created or updated as the application saves changes. Back up any records you need to retain. Do not commit real borrower information to a public repository.

## Suggested improvements
- Validate book identifiers and all user input.
- Persist changes after every successful operation.
- Prevent borrowing an already borrowed book.
- Separate the business logic from terminal prompts.
- Add tests for book creation, borrowing, returning, and malformed JSON.

## Author
Prince Ofuru Solomon — [GitHub](https://github.com/So-Prince)

*Educational project using local JSON storage; not a multi-user library system.*