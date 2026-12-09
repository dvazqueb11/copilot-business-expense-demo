import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path

from build_dashboard import build_html
from expense_analytics import HERE, load_budgets, load_records, review_reasons, summarize
from expense_summary import load_expenses, parse_amount, print_report, total_by_category
from generate_demo_data import FIELDS, generate, write_csv


def expense(**changes):
    row = {
        "expense_id": "DEMO-1", "date": "2026-10-01", "employee_id": "PERSON-001",
        "department": "Finance", "category": "Meals", "description": "Fictional lunch",
        "amount": "100.00", "receipt": "yes", "approval": "approved",
    }
    return {**row, **changes}


class ExpenseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def records(self, rows):
        path = self.folder / "expenses.csv"
        write_csv(path, FIELDS, rows)
        return load_records(path)

    def test_exact_money_and_invalid_values(self):
        for value in ("", "abc", "NaN", "Infinity", "-Infinity", "1.001", "1e99999", "1000000001"):
            with self.subTest(value=value):
                self.assertIsNone(parse_amount(value))
        totals, skipped = total_by_category([
            {"category": " ", "amount": "0.10"},
            {"category": "", "amount": "0.20"},
            {"category": " ", "amount": "-0.05"},
            {"category": "Meals", "amount": "NaN"},
        ])
        self.assertEqual(totals, {"Uncategorized": Decimal("0.25")})
        self.assertEqual(skipped, 1)

    def test_starter_report_preserved(self):
        rows = load_expenses(HERE / "sample_expenses.csv")
        totals, skipped = total_by_category(rows)
        self.assertEqual(len(rows), 20)
        self.assertEqual(sum(totals.values()), Decimal("2161.49"))
        self.assertEqual(skipped, 1)
        output = io.StringIO()
        with redirect_stdout(output):
            print_report(totals, skipped)
        self.assertIn("$  2,161.49", output.getvalue())

    def test_empty_and_malformed_csv(self):
        path = self.folder / "input.csv"
        path.write_text("wrong,headings\n1,2\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "columns"):
            load_expenses(path)
        path.write_text("category,amount\nMeals,12,unexpected\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "more values"):
            load_expenses(path)
        path.write_text("category,amount\n", encoding="utf-8")
        self.assertEqual(load_expenses(path), [])
        with self.assertRaisesRegex(ValueError, "missing columns"):
            load_records(path)

    def test_review_boundaries_duplicates_and_invalid_dates(self):
        rows = self.records([
            expense(), expense(amount="100.01"),
            expense(expense_id="DEMO-3", date="2026-02-30", amount="bad"),
            expense(expense_id="DEMO-4", category="Travel", amount="-20.00", receipt="no", approval="pending"),
        ])
        self.assertNotIn("Meal above example limit", review_reasons(rows[0]))
        self.assertIn("Meal above example limit", review_reasons(rows[1]))
        self.assertIn("Duplicate expense ID (included; verify)", rows[0]["issues"])
        self.assertIn("Duplicate expense ID (included; verify)", rows[1]["issues"])
        self.assertEqual(rows[2]["month"], "")
        self.assertIn("Invalid date", rows[2]["issues"])
        self.assertEqual(len(review_reasons(rows[3])), 3)
        self.assertEqual(summarize(rows, [])["total_cents"], 18001)
        self.assertEqual(summarize(rows, [], "2026-10")["rows"], 3)
        self.assertEqual(summarize(rows, [], department="Unknown")["rows"], 0)
        self.assertEqual(summarize([], [])["total_cents"], 0)

    def test_budget_grain_missing_budget_and_undated_spend(self):
        records = self.records([
            expense(amount="150.00"),
            expense(expense_id="DEMO-2", date="bad", amount="30.00"),
            expense(expense_id="DEMO-3", department="Sales", amount="25.00"),
        ])
        budgets = [
            {"month": "2026-10", "department": "Finance", "cents": 10000},
            {"month": "2026-10", "department": "People", "cents": 5000},
        ]
        result = summarize(records, budgets)
        self.assertEqual(result["total_cents"], 20500)
        self.assertEqual(result["budgets"], [
            {"month": "2026-10", "department": "Finance", "actual_cents": 15000, "budget_cents": 10000, "variance_cents": 5000},
            {"month": "2026-10", "department": "People", "actual_cents": 0, "budget_cents": 5000, "variance_cents": -5000},
            {"month": "2026-10", "department": "Sales", "actual_cents": 2500, "budget_cents": None, "variance_cents": None},
        ])

    def test_budget_validation(self):
        path = self.folder / "budgets.csv"
        for body in (
            "2026-13,Finance,100\n",
            "2026-10,Finance,NaN\n",
            "2026-10,Finance,-1\n",
            "2026-10,Finance,100\n2026-10,Finance,100\n",
        ):
            path.write_text("month,department,budget\n" + body, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid or duplicate"):
                load_budgets(path)

    def test_data_is_repeatable_and_totals_reconcile(self):
        with redirect_stdout(io.StringIO()):
            generate(self.folder)
        before = (self.folder / "expenses.csv").read_bytes()
        with redirect_stdout(io.StringIO()):
            generate(self.folder)
        self.assertEqual(before, (self.folder / "expenses.csv").read_bytes())
        records = load_records(self.folder / "expenses.csv")
        budgets = load_budgets(self.folder / "budgets.csv")
        self.assertEqual(len(records), 720)
        self.assertEqual(len(budgets), 36)
        report = summarize(records, budgets)
        self.assertEqual(sum(report["category_cents"].values()), report["total_cents"])
        months = sorted({row["month"] for row in records if row["month"]})
        dated_total = sum(summarize(records, budgets, month)["total_cents"] for month in months)
        undated_total = sum(row["cents"] or 0 for row in records if not row["month"])
        self.assertEqual(dated_total + undated_total, report["total_cents"])
        original_total = report["total_cents"]
        strict = summarize(records, budgets, meal_limit=5000)
        self.assertGreater(len(strict["review"]), len(report["review"]))
        self.assertEqual(strict["total_cents"], original_total)

    def test_dashboard_embeds_data_without_executable_markup(self):
        hostile = "</script><script>alert('demo')</script>"
        records = self.records([expense(description=hostile)])
        rendered = build_html(records, [])
        self.assertNotIn(hostile, rendered)
        self.assertNotIn("__DEMO_DATA__", rendered)
        payload = rendered.split('<script id="demo-data" type="application/json">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(payload)["records"][0]["description"], hostile)

    def test_cli_errors_and_working_directory_independence(self):
        for script, args in (
            ("expense_summary.py", []),
            ("expense_analytics.py", ["--month", "2026-10", "--department", "Sales"]),
            ("build_dashboard.py", ["--output", str(self.folder / "dashboard.html")]),
        ):
            result = subprocess.run(
                [sys.executable, str(HERE / script), *args],
                cwd=self.folder, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run(
            [sys.executable, str(HERE / "expense_analytics.py"), "--month", "not-a-month"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Error:", result.stderr)
        self.assertNotIn("Net spend", result.stdout)


if __name__ == "__main__":
    unittest.main()
