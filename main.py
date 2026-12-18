"""Command-line interface for the expense tracker.

Examples
--------
Add an expense (date defaults to today)::

    python3 main.py add 250 food --note "Lunch with friends"
    python3 main.py add 499 transport --note "Monthly bus pass" --date 2026-12-01

List, delete, and summarise::

    python3 main.py list
    python3 main.py list --month 2026-12
    python3 main.py delete 3
    python3 main.py summary
    python3 main.py summary --month 2026-12

Expenses are saved in ``expenses.json`` next to this file by default.
Use ``--file`` to store them somewhere else (the tests do this).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from expense_tracker import (
    Expense,
    add_expense,
    delete_expense,
    filter_by_month,
    load_expenses,
    save_expenses,
    summary_by_category,
    summary_by_month,
    total_amount,
)

DEFAULT_FILE = Path(__file__).parent / "expenses.json"
CURRENCY = "Rs."  # change this one line if you prefer another currency label


def format_money(amount: float) -> str:
    return f"{CURRENCY} {amount:,.2f}"


def print_expenses(expenses: list[Expense]) -> None:
    if not expenses:
        print("No expenses found.")
        return
    print(f"{'ID':<5}{'Date':<13}{'Category':<15}{'Amount':>12}  Note")
    print("-" * 72)
    for expense in sorted(expenses, key=lambda e: (e.date, e.id)):
        print(f"{expense.id:<5}{expense.date:<13}{expense.category:<15}"
              f"{format_money(expense.amount):>12}  {expense.note}")
    print("-" * 72)
    print(f"Total: {format_money(total_amount(expenses))} "
          f"({len(expenses)} expense{'s' if len(expenses) != 1 else ''})")


def command_add(args: argparse.Namespace) -> None:
    expenses = load_expenses(args.file)
    expense = add_expense(
        expenses,
        amount=args.amount,
        category=args.category,
        note=args.note,
        expense_date=args.date,
    )
    save_expenses(args.file, expenses)
    print(f"Added expense #{expense.id}: {format_money(expense.amount)} "
          f"on {expense.category} ({expense.date})"
          + (f" - {expense.note}" if expense.note else ""))


def command_list(args: argparse.Namespace) -> None:
    expenses = load_expenses(args.file)
    if args.month:
        expenses = filter_by_month(expenses, args.month)
        print(f"Expenses in {args.month}\n")
    print_expenses(expenses)


def command_delete(args: argparse.Namespace) -> None:
    expenses = load_expenses(args.file)
    removed = delete_expense(expenses, args.id)
    save_expenses(args.file, expenses)
    print(f"Deleted expense #{removed.id}: {format_money(removed.amount)} "
          f"on {removed.category} ({removed.date})")


def command_summary(args: argparse.Namespace) -> None:
    expenses = load_expenses(args.file)
    if args.month:
        expenses = filter_by_month(expenses, args.month)
        print(f"Summary for {args.month}\n")
    else:
        print("Summary (all time)\n")

    if not expenses:
        print("No expenses found.")
        return

    print("By category")
    for category, amount in summary_by_category(expenses).items():
        print(f"  {category:<15} {format_money(amount):>12}")

    if not args.month:
        print("\nBy month")
        for month, amount in summary_by_month(expenses).items():
            print(f"  {month:<15} {format_money(amount):>12}")

    print(f"\nTotal: {format_money(total_amount(expenses))} "
          f"({len(expenses)} expense{'s' if len(expenses) != 1 else ''})")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Track personal expenses from the command line (JSON storage)."
    )
    parser.add_argument(
        "--file", default=str(DEFAULT_FILE),
        help="JSON file to store expenses in (default: expenses.json)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add = subparsers.add_parser("add", help="Add a new expense")
    add.add_argument("amount", type=float, help="Amount spent, e.g. 250")
    add.add_argument("category", help="Category, e.g. food, transport, books")
    add.add_argument("--note", default="", help="Optional note")
    add.add_argument("--date", default=None,
                     help="Date as YYYY-MM-DD (default: today)")

    list_cmd = subparsers.add_parser("list", help="List expenses")
    list_cmd.add_argument("--month", default=None,
                          help="Only show this month, as YYYY-MM")

    delete = subparsers.add_parser("delete", help="Delete an expense by ID")
    delete.add_argument("id", type=int, help="ID shown in the list command")

    summary = subparsers.add_parser("summary", help="Totals by category and month")
    summary.add_argument("--month", default=None,
                         help="Only summarise this month, as YYYY-MM")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    commands = {
        "add": command_add,
        "list": command_list,
        "delete": command_delete,
        "summary": command_summary,
    }
    try:
        commands[args.command](args)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
