"""Rebuild deterministic, entirely fictional expense and budget CSVs."""

import csv
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEPARTMENTS = ("Finance", "People", "Operations", "Sales", "Technology", "Marketing")
CATEGORIES = {
    "Travel": (4500, 85000),
    "Meals": (1200, 18000),
    "Software": (1500, 42000),
    "Training": (7500, 65000),
    "Office Supplies": (800, 14000),
}
FIELDS = (
    "expense_id", "date", "employee_id", "department", "category",
    "description", "amount", "receipt", "approval",
)


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def generate(output_dir=HERE / "data"):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    expenses = []
    budgets = []
    for month in range(5, 11):
        for department_index, department in enumerate(DEPARTMENTS):
            budgets.append({
                "month": f"2026-{month:02d}", "department": department,
                "budget": f"{3500 + department_index * 500:.2f}",
            })
            for entry in range(20):
                number = len(expenses) + 1
                category = tuple(CATEGORIES)[entry % len(CATEGORIES)]
                low, high = CATEGORIES[category]
                cents = rng.randint(low, high)
                if department == "Sales" and month >= 9 and category == "Travel":
                    cents *= 2
                amount = f"{cents // 100}.{cents % 100:02d}"
                if number % 53 == 0:
                    amount = ""
                elif number % 79 == 0:
                    amount = "not recorded"
                elif number % 67 == 0:
                    amount = f"-{amount}"
                row = {
                    "expense_id": f"DEMO-{number:04d}",
                    "date": f"2026-{month:02d}-{entry + 1:02d}",
                    "employee_id": f"PERSON-{department_index * 10 + entry % 8 + 1:03d}",
                    "department": department,
                    "category": category,
                    "description": f"Fictional {category.lower()} purchase {number}",
                    "amount": amount,
                    "receipt": "no" if number % 11 == 0 else "yes",
                    "approval": "pending" if number % 9 == 0 else "approved",
                }
                if number % 97 == 0:
                    row["expense_id"] = expenses[-1]["expense_id"]
                if number == 211:
                    row["date"] = "2026-06-31"
                expenses.append(row)
    write_csv(output_dir / "expenses.csv", FIELDS, expenses)
    write_csv(output_dir / "budgets.csv", ("month", "department", "budget"), budgets)
    print(f"Created {len(expenses)} synthetic expenses and {len(budgets)} budgets.")


if __name__ == "__main__":
    generate()
