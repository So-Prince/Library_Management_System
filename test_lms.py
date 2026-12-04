import json
import tempfile
import unittest
from pathlib import Path

from lms import Lms


class LibraryManagementTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "library.json"
        self.library = Lms(self.data_file)

    def tearDown(self):
        self.temp_dir.cleanup()

    def add_sample_book(self):
        return self.library.add_book("Science", "A Brief History of Time", "Stephen Hawking")

    def test_missing_file_starts_with_empty_collection(self):
        self.assertEqual(self.library.data, [])

    def test_add_book_persists_record(self):
        self.add_sample_book()
        reloaded = Lms(self.data_file)
        self.assertEqual(len(reloaded.data), 1)
        self.assertEqual(reloaded.data[0]["Book_name"], "A Brief History of Time")

    def test_add_book_rejects_missing_required_fields(self):
        with self.assertRaises(ValueError):
            self.library.add_book("", "Title", "Author")

    def test_search_is_case_insensitive(self):
        self.add_sample_book()
        results = self.library.search_books("HAWKING")
        self.assertEqual(len(results), 1)

    def test_borrow_and_return_book(self):
        self.add_sample_book()
        borrowed = self.library.borrow_book(1)
        self.assertTrue(borrowed["Borrowed"])
        returned = self.library.return_book(1)
        self.assertFalse(returned["Borrowed"])
        self.assertNotIn("DateBorrowed", returned)

    def test_cannot_borrow_book_twice(self):
        self.add_sample_book()
        self.library.borrow_book(1)
        with self.assertRaises(ValueError):
            self.library.borrow_book(1)

    def test_cannot_return_available_book(self):
        self.add_sample_book()
        with self.assertRaises(ValueError):
            self.library.return_book(1)

    def test_invalid_book_number_is_rejected(self):
        self.add_sample_book()
        with self.assertRaises(ValueError):
            self.library.borrow_book(0)
        with self.assertRaises(ValueError):
            self.library.remove_book(2)

    def test_cannot_remove_borrowed_book(self):
        self.add_sample_book()
        self.library.borrow_book(1)
        with self.assertRaises(ValueError):
            self.library.remove_book(1)

    def test_remove_book_persists(self):
        self.add_sample_book()
        self.library.remove_book(1)
        self.assertEqual(Lms(self.data_file).data, [])

    def test_malformed_json_is_not_silently_overwritten(self):
        self.data_file.write_text("{broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            Lms(self.data_file)


if __name__ == "__main__":
    unittest.main()
