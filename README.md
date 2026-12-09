# Business expense explorer

A customer-neutral, public-shareable Copilot workshop for **business users**:
understand an inherited script, investigate spending, compare budgets, test
example rules, and draft an evidence-based leadership update.

**All records are synthetic.** No real people, customers, suppliers, receipts,
credentials or company policies are included. Figures are fictional USD.

## Start here

**No installation:** download this folder and open `expense_dashboard.html` in
a modern browser. It works offline. If viewing files on GitHub, download the
repository first; GitHub's file viewer does not run the dashboard.

**With Python 3.11+:** no packages, API keys, database or server required.

```text
python expense_summary.py
python expense_analytics.py --month 2026-10 --department Sales
python build_dashboard.py
python -m unittest discover -s tests -v
```

On Windows, use `py` if `python` is unavailable; on macOS/Linux, try `python3`.
Open the generated `expense_dashboard.html`. File paths in code are relative
to the scripts, not the terminal's current directory.

## What business users can demo

- **Explain a process:** a small starter script and 20-row CSV.
- **Explore spending:** 720 fictional expenses, six departments, five categories,
  six months (May-October 2026), category/team/month charts.
- **Compare budget and actual:** 36 monthly department budgets; positive
  variance means over budget. Unbudgeted spend is explicitly unknown.
- **Try policy scenarios:** editable meal/travel limits, missing receipt checks,
  pending/rejected approvals, duplicate IDs and refund review.
- **Investigate quality:** invalid amounts and an impossible date are intentional.
- **Communicate:** download a deterministic briefing, then use Copilot to rewrite
  it for a different audience while preserving numbers and caveats.
- **Export evidence:** filtered review CSV with original source lines.

The dashboard makes no network requests and contains no telemetry. Copilot
itself needs its own approved license/service access and connectivity.

## Files and commands

| File | Purpose |
|---|---|
| [DEMO_GUIDE.md](DEMO_GUIDE.md) | Facilitation plan, prompts, role-based practice and troubleshooting |
| [DATA_DICTIONARY.md](DATA_DICTIONARY.md) | Schemas, accounting conventions, deliberate issues and example rules |
| [expense_summary.py](expense_summary.py) | Beginner-friendly category report |
| [sample_expenses.csv](sample_expenses.csv) | Original 20-row introductory data |
| [expense_analytics.py](expense_analytics.py) | Validated detailed report with month/team filters |
| [data/expenses.csv](data/expenses.csv) | Larger synthetic dataset |
| [data/budgets.csv](data/budgets.csv) | Budgets at month/department grain |
| [build_dashboard.py](build_dashboard.py) | Builds a self-contained HTML file |
| [dashboard_template.html](dashboard_template.html) | Dashboard UI and offline interaction logic |
| [expense_dashboard.html](expense_dashboard.html) | Ready-to-open dashboard with embedded synthetic data |
| [tests/](tests/) | Standard-library regression tests |

Regenerate the advanced CSVs (overwrites those files with the same seeded data):

```text
python generate_demo_data.py
python build_dashboard.py
```

Export a JSON analysis:

```text
python expense_analytics.py --month 2026-10 --json october-report.json
```

Custom inputs must match the documented schemas:

```text
python build_dashboard.py --expenses data/expenses.csv --budgets data/budgets.csv --output my-dashboard.html
```

## Trust the method, then verify the answer

Money uses exact decimal parsing and integer cents, not floating-point
accumulation. Invalid amounts are excluded and flagged, never silently zeroed.
Duplicate IDs are flagged but not automatically removed. Credits reduce net
spend. All approval statuses are included. Invalid-date amounts remain in the
all-period total but not monthly analysis. A flagged row is not a proven violation,
fraud, or savings opportunity. This is a learning tool, not an accounting system.

Tests cover exact money, malformed inputs, rules, duplicate handling, budget
grain, escaping, deterministic generation and running scripts from another
directory. GitHub Actions runs tests and checks reproducible generated assets.

## Before making a public repository

- Share **this folder only**, not its parent folders.
- Review every file, including hidden files, generated HTML and CSV exports.
- Generated HTML embeds the entire input dataset, not just the visible filter.
  Never build a publicly shared dashboard from real business or personal data.
- Keep synthetic examples; do not add real receipts, emails or credentials.
- Review any future Git history before publishing; deleting a file does not
  erase past commits.
- Confirm that any future contributions can be shared under this repository's license.

No hosted services, automatic approvals, email sending or production integrations.

## License

[MIT](LICENSE).
