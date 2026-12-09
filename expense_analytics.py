"""Validated expense analysis shared by the report and offline dashboard."""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from expense_summary import load_expenses, parse_amount

HERE = Path(__file__).resolve().parent
REQUIRED = {
    "expense_id", "date", "employee_id", "department", "category",
    "description", "amount", "receipt", "approval",
}


def load_records(path):
    rows = load_expenses(path)
    with open(path, newline="", encoding="utf-8-sig") as stream:
        fields = csv.DictReader(stream).fieldnames or []
    missing = REQUIRED.difference(fields)
    if missing:
        raise ValueError(f"Expense CSV missing columns: {', '.join(sorted(missing))}")
    records = []
    for line, row in enumerate(rows, 2):
        issues = []
        text_date = (row.get("date") or "").strip()
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text_date):
                raise ValueError
            date.fromisoformat(text_date)
            month = text_date[:7]
        except ValueError:
            month = ""
            issues.append("Invalid date")
        amount = parse_amount(row.get("amount"))
        if amount is None:
            issues.append("Missing or invalid amount")
        record = {key: (row.get(key) or "").strip() for key in sorted(REQUIRED)}
        record["department"] = record["department"] or "Unassigned"
        record["category"] = record["category"] or "Uncategorized"
        for key in ("expense_id", "employee_id", "department", "category"):
            if not (row.get(key) or "").strip():
                issues.append(f"Missing {key}")
        record["receipt"] = record["receipt"].lower()
        record["approval"] = record["approval"].lower()
        if record["receipt"] not in {"yes", "no"}:
            issues.append("Invalid receipt status")
        if record["approval"] not in {"approved", "pending", "rejected"}:
            issues.append("Invalid approval status")
        record.update(
            source_line=line, month=month,
            cents=int(amount * 100) if amount is not None else None,
            issues=issues,
        )
        records.append(record)
    counts = Counter(record["expense_id"] for record in records if record["expense_id"])
    for record in records:
        if counts[record["expense_id"]] > 1:
            record["issues"].append("Duplicate expense ID (included; verify)")
    return records


def load_budgets(path):
    budgets = []
    seen = set()
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not {"month", "department", "budget"}.issubset(reader.fieldnames or []):
            raise ValueError("Budget CSV must have month, department and budget columns.")
        for line, row in enumerate(reader, 2):
            month = (row.get("month") or "").strip()
            department = (row.get("department") or "").strip()
            amount = parse_amount(row.get("budget"))
            key = (month, department)
            if (
                None in row or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month)
                or not department or amount is None or amount < 0 or key in seen
            ):
                raise ValueError(f"Invalid or duplicate budget at line {line}.")
            seen.add(key)
            budgets.append({"month": month, "department": department, "cents": int(amount * 100)})
    return budgets


def review_reasons(record, meal_limit=10000, travel_limit=40000):
    reasons = list(record["issues"])
    cents = record["cents"]
    if cents is not None:
        if record["category"] == "Meals" and cents > meal_limit:
            reasons.append("Meal above example limit")
        if record["category"] == "Travel" and cents > travel_limit:
            reasons.append("Travel above example limit")
        if cents < 0:
            reasons.append("Refund / credit (verify)")
    if record["receipt"] == "no":
        reasons.append("Missing receipt")
    if record["approval"] == "pending":
        reasons.append("Pending approval")
    if record["approval"] == "rejected":
        reasons.append("Rejected expense (included; verify)")
    return reasons


def summarize(records, budgets, month="", department="", meal_limit=10000, travel_limit=40000):
    selected = [
        row for row in records
        if (not month or row["month"] == month)
        and (not department or row["department"] == department)
    ]
    totals = defaultdict(int)
    review = []
    actuals = defaultdict(int)
    for row in selected:
        if row["cents"] is not None:
            totals[row["category"]] += row["cents"]
            if row["month"]:
                actuals[(row["month"], row["department"])] += row["cents"]
        reasons = review_reasons(row, meal_limit, travel_limit)
        if reasons:
            review.append({**row, "reasons": reasons})
    planned = {
        (row["month"], row["department"]): row["cents"] for row in budgets
        if (not month or row["month"] == month)
        and (not department or row["department"] == department)
    }
    comparison = [
        {
            "month": key[0], "department": key[1],
            "actual_cents": actuals.get(key, 0), "budget_cents": planned.get(key),
            "variance_cents": actuals.get(key, 0) - planned[key] if key in planned else None,
        }
        for key in sorted(actuals.keys() | planned.keys())
    ]
    return {
        "rows": len(selected),
        "valid_amounts": sum(row["cents"] is not None for row in selected),
        "total_cents": sum(totals.values()),
        "category_cents": dict(sorted(totals.items(), key=lambda item: (-item[1], item[0]))),
        "invalid_dates": sum(not row["month"] for row in selected),
        "review": review, "budgets": comparison,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expenses", type=Path, default=HERE / "data" / "expenses.csv")
    parser.add_argument("--budgets", type=Path, default=HERE / "data" / "budgets.csv")
    parser.add_argument("--month", default="", help="YYYY-MM")
    parser.add_argument("--department", default="")
    parser.add_argument("--json", type=Path, help="Optional machine-readable report file")
    args = parser.parse_args()
    try:
        records = load_records(args.expenses)
        budgets = load_budgets(args.budgets)
        if args.month and args.month not in {row["month"] for row in records if row["month"]}:
            raise ValueError("Month is not present in the expense data.")
        if args.department and args.department not in {row["department"] for row in records}:
            raise ValueError("Department is not present in the expense data.")
        result = summarize(records, budgets, args.month, args.department)
        if args.json:
            args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print("SYNTHETIC DATA | USD | Example rules, not company policy")
    print(f"Net spend: ${result['total_cents'] / 100:,.2f}")
    print(f"Rows: {result['rows']} | Valid amounts: {result['valid_amounts']}")
    print(f"Review items: {len(result['review'])} | Invalid dates: {result['invalid_dates']}")
    for category, cents in result["category_cents"].items():
        print(f"  {category:<20} ${cents / 100:>12,.2f}")
    print("Budget variance (positive = over budget):")
    for row in result["budgets"]:
        variance = row["variance_cents"]
        label = "NO BUDGET" if variance is None else f"${variance / 100:,.2f}"
        print(f"  {row['month']} {row['department']:<14} {label}")
    print("All numeric rows included, including duplicates, refunds and rejected items.")
    print("Invalid dates stay in all-period totals but are excluded from monthly budgets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
