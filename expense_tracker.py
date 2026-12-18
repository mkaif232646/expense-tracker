"""Core logic for the expense tracker.

Expenses are stored in a single JSON file as a list of objects, e.g.::

    [
      {"id": 1, "amount": 250.0, "category": "food",
       "note": "Lunch with friends", "date": "2026-12-19"}
    ]

Keeping the storage and summary logic in this module (separate from the
command-line interface in ``main.py``) makes it easy to unit-test and
easy to explain: this file knows *what* an expense is and how totals are
computed; ``main.py`` only handles user input and printing.

Only the Python standard library is used.
"""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path


@dataclass
class Expense:
    """One expense entry."""

    id: int
    amount: float
    category: str
    note: str
    date: str  # ISO format: YYYY-MM-DD

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Expense":
        return cls(
            id=int(data["id"]),
            amount=float(data["amount"]),
            category=str(data["category"]),
            note=str(data.get("note", "")),
            date=str(data["date"]),
        )


def validate_date(value: str) -> str:
    """Return ``value`` if it is a real YYYY-MM-DD date, else raise."""
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"Invalid date {value!r}. Use YYYY-MM-DD, e.g. 2026-12-19.")
    return parsed.isoformat()


def load_expenses(path: str | Path) -> list[Expense]:
    """Load expenses from a JSON file; a missing file means 'no expenses'."""
    path = Path(path)
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    data = json.loads(text)
    return [Expense.from_dict(item) for item in data]


def save_expenses(path: str | Path, expenses: list[Expense]) -> None:
    """Save expenses to a JSON file, creating parent folders if needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [expense.to_dict() for expense in expenses]
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def add_expense(
    expenses: list[Expense],
    amount: float,
    category: str,
    note: str = "",
    expense_date: str | None = None,
) -> Expense:
    """Validate and append a new expense, returning the created entry.

    IDs are simply ``max(existing ids) + 1`` -- fine for a single-user
    CLI app, and they stay stable when other entries are deleted.
    """
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    category = category.strip().lower()
    if not category:
        raise ValueError("Category cannot be empty.")
    date_str = validate_date(expense_date) if expense_date else date.today().isoformat()

    next_id = max((e.id for e in expenses), default=0) + 1
    expense = Expense(
        id=next_id,
        amount=round(float(amount), 2),
        category=category,
        note=note.strip(),
        date=date_str,
    )
    expenses.append(expense)
    return expense


def delete_expense(expenses: list[Expense], expense_id: int) -> Expense:
    """Remove the expense with the given ID and return it."""
    for index, expense in enumerate(expenses):
        if expense.id == expense_id:
            return expenses.pop(index)
    raise ValueError(f"No expense found with ID {expense_id}.")


def filter_by_month(expenses: list[Expense], month: str) -> list[Expense]:
    """Return expenses whose date falls in ``month`` (format YYYY-MM)."""
    if len(month) != 7 or month[4] != "-":
        raise ValueError(f"Invalid month {month!r}. Use YYYY-MM, e.g. 2026-12.")
    # Validate that it is a real year-month, e.g. reject 2026-13.
    validate_date(f"{month}-01")
    return [e for e in expenses if e.date.startswith(month)]


def total_amount(expenses: list[Expense]) -> float:
    """Sum of all expense amounts, rounded to 2 decimal places."""
    return round(sum(e.amount for e in expenses), 2)


def summary_by_category(expenses: list[Expense]) -> dict[str, float]:
    """Total spent per category, highest first."""
    totals: dict[str, float] = defaultdict(float)
    for expense in expenses:
        totals[expense.category] += expense.amount
    return dict(
        sorted(
            ((category, round(amount, 2)) for category, amount in totals.items()),
            key=lambda item: item[1],
            reverse=True,
        )
    )


def summary_by_month(expenses: list[Expense]) -> dict[str, float]:
    """Total spent per month (YYYY-MM), in chronological order."""
    totals: dict[str, float] = defaultdict(float)
    for expense in expenses:
        totals[expense.date[:7]] += expense.amount
    return {month: round(totals[month], 2) for month in sorted(totals)}
