# Data and calculation contract

## Introductory data

`sample_expenses.csv` has 20 synthetic rows with date, employee ID, department,
category, description and amount. `expense_summary.py` uses only category and
amount. Its output remains $2,161.49 and one skipped amount.

## Advanced expenses: `data/expenses.csv`

| Field | Meaning |
|---|---|
| expense_id | Fictional record ID; deliberately repeated IDs are flagged on every occurrence |
| date | ISO `YYYY-MM-DD`; impossible/malformed dates are flagged |
| employee_id | Fictional identifier, not a person's name |
| department | Finance, People, Operations, Sales, Technology or Marketing |
| category | Travel, Meals, Software, Training or Office Supplies |
| description | Fictional purchase description |
| amount | USD decimal; up to two fractional digits, negative for credits |
| receipt | `yes` or `no` |
| approval | `approved`, `pending` or `rejected` |

720 rows, May-October 2026. Generator seed is 42. There are 20 rows per
month/department. Each category appears four times per month/department.
Sales travel amounts are deliberately larger in September and October.
This is a constructed exercise, not evidence of a real trend.

Missing/invalid amounts, missing receipts, repeated IDs, negative credits and
pending approvals are injected by deterministic rules in the generator. One
row deliberately uses June 31. The reader also supports rejected approvals,
unknown categories and empty datasets; the supplied dataset need not contain
every supported edge case. Unknown receipt/approval values are flagged.

## Budgets: `data/budgets.csv`

| Field | Meaning |
|---|---|
| month | `YYYY-MM`, month 01-12 |
| department | Team name; join to the expense department |
| budget | Non-negative USD with at most two fractional digits |

One record per month/department; 36 records total. Duplicate budget keys,
invalid months and invalid budgets stop the report with an explicit error.
Missing budgets are **unknown**, never implicitly zero.

## Calculation rules

1. Parse USD amounts exactly; reject blanks, non-numeric and non-finite values,
   sub-cent precision and magnitudes above $1 billion per row.
2. Include every row with a valid amount in net totals, including credits,
   possible duplicates and any approval status. Never deduplicate automatically.
3. Blank/whitespace categories become `Uncategorized`, departments `Unassigned`;
   advanced reports also flag these missing fields.
4. Aggregate by month and department **before** comparing with budgets.
   Variance = actual minus budget; positive means over budget.
5. Exclude invalid-date rows from dated comparisons and month filters, but retain
   their valid amounts in all-period spend. The dashboard displays date counters.
6. Review count is the number of distinct **source rows** with one or more
   reasons, not the number of unique IDs or individual reasons.
7. Threshold comparisons are strictly greater than: exactly $100 is not above
   the default $100 meal rule.
8. Charts show net values; bar length represents magnitude. Read the signed
   currency label when a category/department/month has a net credit.

## Example review rules (not company policy)

- Meals above $100 per row.
- Travel above $400 per row.
- Missing receipts, pending/rejected approvals, credits, duplicate IDs,
  missing required fields, invalid statuses, dates and amounts.

Dashboard threshold controls change only review flags, not recorded spend or
budgets. Exports and briefings reflect the **last applied** selection.
Duplicate flags use the full input file, even when only one occurrence is in
the selected month. Review CSV text is escaped and formula-prefixed cells are
neutralized for spreadsheet viewing.

## Boundaries

This demonstration does not perform currency conversion, tax calculations,
receipt OCR, fraud detection, accounting reconciliation, access control,
formal policy enforcement or forecasting. Budget totals compare recorded
net expenses, not approved-only or paid cash expenditure. Missing amounts
mean the recorded total may be incomplete.

The entire dataset is embedded in generated HTML. Filters are a convenience,
not a privacy or access-control boundary. Do not use real confidential input
for public artifacts.
