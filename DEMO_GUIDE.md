# Facilitator guide: business users and Copilot

Use synthetic data only. This workshop is customer-neutral and does not describe
any organization's policies. No real credentials or business records are needed.
Copilot requires its own access and connectivity; the delivered reports and dashboard do not.

## Preparation (10 minutes)

1. Install Python 3.11 or newer and open this folder in VS Code.
2. Sign in to your approved Copilot environment. Confirm available chat/agent
   features with your administrator; availability varies by license and policy.
3. Run:

   ```text
   python expense_summary.py
   python expense_analytics.py --month 2026-10 --department Sales
   python build_dashboard.py
   python -m unittest discover -s tests -v
   ```

4. Open the prebuilt `expense_dashboard.html` in a browser. Keep a downloaded
   copy available if the live build is slow.
5. Increase the editor font size and close unrelated files and browser tabs.
6. Rehearse the prompts. Copilot responses vary; deterministic reports are the
   evidence, not a guarantee of what the assistant will say.

## Suggested agenda (45-60 minutes)

| Minutes | Activity | Business value |
|---|---|---|
| 0-5 | Data and responsible use | Synthetic versus real data; human review |
| 5-15 | Explain the starter script | Understand an inherited process |
| 15-25 | Explore six months of spending | Ask specific questions and verify totals |
| 25-35 | Change a policy scenario | Separate actual spend from review workload |
| 35-45 | Draft a leadership update | Ground writing in measured evidence |
| 45-60 | Practice and quality challenge | Find missing data and qualify conclusions |

## 1. Understand an inherited process

Open `sample_expenses.csv` (20 rows) and `expense_summary.py`.

```text
Explain this script step by step for a non-technical colleague.
Identify its inputs, outputs, and assumptions. Do not edit anything.
```

Follow up:

```text
What happens to blank amounts, credits, and categories containing only spaces?
Point to the relevant code and distinguish a skipped amount from a zero amount.
```

Run the starter script. Verify $2,161.49, 19 counted rows and one skipped row.
The starter deliberately groups only by category; it is not the advanced validator.

## 2. Ask a focused business question

Open `data/expenses.csv` and `data/budgets.csv`. These contain 720 fictional expense
rows and 36 monthly department budgets, May-October 2026.

```text
Using the local expense and budget files, compare October Sales spend with its
budget. Use the existing analytics script to verify the result. State whether
credits, possible duplicates, pending approvals and invalid amounts are included.
Do not invent an explanation for a variance.
```

Verify with:

```text
python expense_analytics.py --month 2026-10 --department Sales
```

In the dashboard select the same month and department, then **Apply scenario**.
Match the net spend, category totals, review-row count and budget variance.
Ask what evidence would be needed to explain the difference, not just describe it.

## 3. Demonstrate a what-if without changing actuals

Start with all months/departments and the default $100 meal / $400 travel rules.
Note net spend and review count. Set the meal limit to $50 and apply.

```text
Explain why the review queue grew but actual spending did not change.
Why is "flagged spending" not the same as "available savings"?
```

Export the selected review CSV. It includes source line numbers and all reasons
for each row. Find one meal above the limit in the original CSV and check it.
Reset after the exercise.

## 4. Data-quality detective

```text
Identify missing or invalid amounts, impossible dates, duplicate IDs, missing
receipts, credits and pending approvals. Separate data quality from example
policy checks. Explain which issues change totals and which only create flags.
Use source line numbers for a few examples. Do not silently repair the data.
```

Discussion:

- The generator intentionally repeats IDs. Both copies remain in totals.
  An ID match alone does not establish which row, if any, is wrong.
- A June 31 date is deliberately invalid. Its valid amount stays in all-period
  spending, but not a monthly budget comparison.
- Blank amounts are unknown, not zero. Refunds reduce net spend.
- Approval and receipt flags are workflow prompts, not evidence of wrongdoing.
- Budgets cannot be joined to individual expense rows and summed repeatedly:
  aggregate actuals to month/department before comparing.

## 5. Turn evidence into a leadership update

Download the dashboard's briefing, which is an offline **template**, not AI output.
Then ask Copilot:

```text
Rewrite this verified expense briefing as an email to a department lead:
three bullets, one clear action, under 150 words. Preserve every number and
caveat. Do not invent causes, savings, forecasts, or policy violations.
Do not send the email.
```

For a different audience:

```text
Rewrite the same findings as a five-sentence operations update. Explain
"variance" without jargon. Put unresolved data-quality questions last.
```

Verify every number and the chosen filters before using the draft.

## 6. Optional live-build moment

Use a copy of the folder so the tested fallback stays intact.
Switch to Agent mode only if approved and available:

```text
In this existing offline dashboard, add a receipt-status filter. Keep all data
local, use no internet libraries, and preserve the current calculations.
Explain whether the budget comparison should change when filtering receipts.
Ask me to decide that behavior before changing code. Add focused tests.
```

The lesson is clarifying a business rule before implementation, not maximizing
the number of files generated. Review changes and run tests before accepting.
Do not have the assistant approve expenses or send communications automatically.

## Practice prompts by role

| Role | Prompt |
|---|---|
| Finance | Which month/department combinations are over budget? Show actual, budget, variance and caveats. |
| People team | Explain training spend by department without inferring employee performance. |
| Operations | Draft a checklist for resolving missing receipts and invalid amounts, with human owners to be assigned. |
| Department lead | Summarize my selected team's spending and give three questions to ask before taking action. |
| Analyst | Reconcile category totals, monthly totals and the all-period total. Explain any difference. |

## Troubleshooting

| Problem | Response |
|---|---|
| `python` not found | Try `py` on Windows or `python3` on macOS/Linux; install an approved Python runtime if needed. |
| No Python available | Open the prebuilt dashboard; use the script as a reading exercise. |
| Copilot cannot see a file | Open it in the editor and attach it using the chat file picker. |
| Agent mode unavailable | Use Ask mode and the prebuilt dashboard. |
| CSV schema error | Restore the synthetic file or rerun `python generate_demo_data.py`; this overwrites the two advanced CSVs. |
| Filters seem unchanged | Click **Apply scenario**; export and briefing reflect the last applied selection. |
| Missing data looks like zero | Check validity counters and source rows; do not infer unknown amounts. |

Close with: **What did the assistant get right, and what did you verify yourself?**
