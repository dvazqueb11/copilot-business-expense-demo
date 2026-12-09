"""Build a self-contained offline dashboard, with no third-party dependencies."""

import argparse
import csv
import json
import sys
from pathlib import Path

from expense_analytics import HERE, load_budgets, load_records


def build_html(records, budgets):
    template = (HERE / "dashboard_template.html").read_text(encoding="utf-8")
    payload = json.dumps({"records": records, "budgets": budgets}, ensure_ascii=True)
    # Prevent a CSV value from closing the embedded JSON script element.
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return template.replace("__DEMO_DATA__", payload)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expenses", type=Path, default=HERE / "data" / "expenses.csv")
    parser.add_argument("--budgets", type=Path, default=HERE / "data" / "budgets.csv")
    parser.add_argument("--output", type=Path, default=HERE / "expense_dashboard.html")
    args = parser.parse_args(argv)
    try:
        output = build_html(load_records(args.expenses), load_budgets(args.budgets))
        args.output.write_text(output, encoding="utf-8", newline="\n")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Dashboard written: {args.output.name}. Open it in your browser.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
