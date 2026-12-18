"""Tests for the expense tracker core logic and JSON storage.

Run from the project folder with:
    python3 -m unittest discover -s tests -v
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from expense_tracker import (  # noqa: E402
    add_expense,
    delete_expense,
    filter_by_month,
    load_expenses,
    save_expenses,
    summary_by_category,
    summary_by_month,
    total_amount,
)


class TestAddAndDelete(unittest.TestCase):
    def test_add_assigns_increasing_ids(self):
        expenses = []
        first = add_expense(expenses, 250, "Food", "Lunch", "2026-12-19")
        second = add_expense(expenses, 100, "transport", "", "2026-12-19")
        self.assertEqual((first.id, second.id), (1, 2))
        # Category is normalised to lowercase.
        self.assertEqual(first.category, "food")
        self.assertEqual(len(expenses), 2)

    def test_add_rejects_non_positive_amount(self):
        with self.assertRaises(ValueError):
            add_expense([], 0, "food")
        with self.assertRaises(ValueError):
            add_expense([], -50, "food")

    def test_add_rejects_bad_date(self):
        with self.assertRaises(ValueError):
            add_expense([], 100, "food", "", "19-12-2026")
        with self.assertRaises(ValueError):
            add_expense([], 100, "food", "", "2026-13-01")

    def test_delete_removes_only_the_right_entry(self):
        expenses = []
        add_expense(expenses, 250, "food", "", "2026-12-19")
        add_expense(expenses, 100, "transport", "", "2026-12-19")
        removed = delete_expense(expenses, 1)
        self.assertEqual(removed.category, "food")
        self.assertEqual([e.id for e in expenses], [2])
        # New IDs do not reuse the deleted one.
        self.assertEqual(add_expense(expenses, 50, "books").id, 3)

    def test_delete_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            delete_expense([], 99)


class TestSummaries(unittest.TestCase):
    def setUp(self):
        self.expenses = []
        add_expense(self.expenses, 250, "food", "Lunch", "2026-12-05")
        add_expense(self.expenses, 150, "food", "Snacks", "2026-12-19")
        add_expense(self.expenses, 499, "transport", "Bus pass", "2026-12-01")
        add_expense(self.expenses, 999, "books", "ML textbook", "2026-11-15")

    def test_total_amount(self):
        self.assertEqual(total_amount(self.expenses), 1898.0)

    def test_summary_by_category_sorted_highest_first(self):
        summary = summary_by_category(self.expenses)
        self.assertEqual(summary["food"], 400.0)
        self.assertEqual(list(summary)[0], "books")  # 999 is the largest

    def test_summary_by_month(self):
        summary = summary_by_month(self.expenses)
        self.assertEqual(summary, {"2026-11": 999.0, "2026-12": 899.0})

    def test_filter_by_month(self):
        december = filter_by_month(self.expenses, "2026-12")
        self.assertEqual(len(december), 3)
        with self.assertRaises(ValueError):
            filter_by_month(self.expenses, "2026-13")


class TestJsonStorage(unittest.TestCase):
    def test_save_and_load_round_trip(self):
        expenses = []
        add_expense(expenses, 250.5, "food", "Lunch", "2026-12-19")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nested" / "expenses.json"
            save_expenses(path, expenses)
            loaded = load_expenses(path)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].amount, 250.5)
        self.assertEqual(loaded[0].note, "Lunch")

    def test_missing_file_loads_as_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(load_expenses(Path(tmp) / "nope.json"), [])


if __name__ == "__main__":
    unittest.main()
