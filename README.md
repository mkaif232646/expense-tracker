# Expense Tracker

A command-line app to track personal expenses — add, list, delete, and
summarise spending by category and month. Data is stored in a local JSON
file, and everything is built with the Python standard library only.

> Built as a learning project while studying Python and AIML.

## Features

- Add an expense with amount, category, optional note, and date
  (defaults to today)
- List all expenses in a clean table, optionally filtered by month
- Delete an expense by its ID
- Summary totals **by category** and **by month**
- Input validation (positive amounts, real calendar dates)
- JSON storage — your data stays in a readable `expenses.json` file
  (which is git-ignored, so personal spending is never committed)
- Unit tests for the core logic and storage

## Tech

- Python 3 (standard library only — `json`, `argparse`, `dataclasses`,
  `datetime`, `unittest`)
- No database or external packages needed

## How to run

```bash
# Add expenses (date is optional; it defaults to today)
python3 main.py add 250 food --note "Lunch with friends"
python3 main.py add 499 transport --note "Monthly bus pass" --date 2026-12-01

# List everything, or just one month
python3 main.py list
python3 main.py list --month 2026-12

# Delete by the ID shown in the list
python3 main.py delete 3

# Totals by category and month (or one month only)
python3 main.py summary
python3 main.py summary --month 2026-12

# Run the tests
python3 -m unittest discover -s tests -v
```

## Example output

Starting from no saved expenses:

```text
$ python3 main.py add 250 food --note "Lunch with friends" --date 2026-12-19
Added expense #1: Rs. 250.00 on food (2026-12-19) - Lunch with friends

$ python3 main.py add 499 transport --note "Monthly bus pass" --date 2026-12-01
Added expense #2: Rs. 499.00 on transport (2026-12-01) - Monthly bus pass

$ python3 main.py add 999 books --note "ML textbook" --date 2026-11-15
Added expense #3: Rs. 999.00 on books (2026-11-15) - ML textbook

$ python3 main.py add 150 food --note "Snacks" --date 2026-12-19
Added expense #4: Rs. 150.00 on food (2026-12-19) - Snacks

$ python3 main.py list
ID   Date         Category             Amount  Note
------------------------------------------------------------------------
3    2026-11-15   books            Rs. 999.00  ML textbook
2    2026-12-01   transport        Rs. 499.00  Monthly bus pass
1    2026-12-19   food             Rs. 250.00  Lunch with friends
4    2026-12-19   food             Rs. 150.00  Snacks
------------------------------------------------------------------------
Total: Rs. 1,898.00 (4 expenses)

$ python3 main.py summary
Summary (all time)

By category
  books             Rs. 999.00
  transport         Rs. 499.00
  food              Rs. 400.00

By month
  2026-11           Rs. 999.00
  2026-12           Rs. 899.00

Total: Rs. 1,898.00 (4 expenses)

$ python3 main.py delete 4
Deleted expense #4: Rs. 150.00 on food (2026-12-19)
```

## Project structure

```text
expense-tracker/
├── main.py               # CLI: add / list / delete / summary commands
├── expense_tracker.py    # Expense model, JSON storage, summaries
└── tests/
    └── test_expense_tracker.py
```

The logic and the interface are kept in separate files on purpose:
`expense_tracker.py` can be tested without simulating terminal input,
and `main.py` only deals with arguments and printing.

## What I learned

- Designing a small CLI with `argparse` subcommands
- Using `dataclasses` to model a record cleanly
- Reading and writing JSON safely, including the "file doesn't exist yet"
  case
- Validating user input (amounts, dates, months) and failing with clear
  error messages instead of tracebacks
- Aggregating data with dictionaries for category/month summaries
- Why personal data files belong in `.gitignore`

## Future improvements

- Monthly budget limit with a warning when spending crosses it
- Export expenses to CSV for analysis in a spreadsheet
- Edit an existing expense instead of delete + re-add
- Search expenses by keyword in the note
- A simple bar chart of monthly spending in the terminal
- Move storage to SQLite if the data grows
