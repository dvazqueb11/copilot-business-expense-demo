"""
Expense summary - Session 01 demo script.

Reads sample_expenses.csv (synthetic data only) and prints the total
spend for each category, largest first, plus a grand total.

Run it from this folder with:
    python expense_summary.py
"""

import csv
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

INPUT_FILE = Path(__file__).resolve().parent / "sample_expenses.csv"


def load_expenses(path):
    """Read the CSV file and return a list of rows (one dictionary per row)."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not {"category", "amount"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV must have category and amount columns.")
        rows = list(reader)
        if any(None in row for row in rows):
            raise ValueError("CSV contains rows with more values than column headings.")
        return rows


def parse_amount(text):
    """Return exact USD dollars, or None for invalid/non-finite amounts."""
    try:
        amount = Decimal((text or "").strip())
    except InvalidOperation:
        return None
    if not amount.is_finite() or amount.copy_abs() > Decimal("1000000000"):
        return None
    if amount * 100 != (amount * 100).to_integral_value():
        return None
    return amount


def total_by_category(rows):
    """Add up the amount for each category.

    Rows with a missing or non-numeric amount are skipped and counted,
    so one bad row does not stop the whole report.
    """
    totals = defaultdict(Decimal)
    skipped = 0
    for row in rows:
        amount = parse_amount(row.get("amount"))
        if amount is None:
            skipped += 1
            continue
        category = (row.get("category") or "").strip() or "Uncategorized"
        totals[category] += amount
    return totals, skipped


def print_report(totals, skipped):
    """Print each category's total, largest first, then the grand total."""
    print("Spend by category")
    print("-" * 32)
    for category, amount in sorted(totals.items(), key=lambda item: item[1], reverse=True):
        print(f"{category:<20} ${amount:>10,.2f}")
    print("-" * 32)
    print(f"{'Total':<20} ${sum(totals.values()):>10,.2f}")
    if skipped:
        print(f"\nNote: {skipped} row(s) skipped because the amount was missing or invalid.")


def main():
    rows = load_expenses(INPUT_FILE)
    totals, skipped = total_by_category(rows)
    print_report(totals, skipped)


if __name__ == "__main__":
    main()
