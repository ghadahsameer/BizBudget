# BizBudget

Web budgeting app for small and home businesses in Jordan (graduation project).
The team are beginners: explain simply, step by step, never skip a step.

## Stack
Python 3, Flask, SQLite (sqlite3 module, no ORM), Jinja templates,
Bootstrap 5 RTL + LTR (CDN), Chart.js (CDN), NumPy. No Node build tools.

## Rules
- Two languages: Arabic (default, RTL) and English (LTR). The user switches
  from the navbar; base.html sets lang/dir and the matching Bootstrap file.
- All visible text comes from app/labels.py with t("KEY"), in BOTH "ar" and
  "en". No hard-coded text in templates or flash messages.
- Default categories are shown with category_name(row) (translated by
  category_key); categories the user creates are shown as typed.
- Money is stored as integer fils (1 JOD = 1,000 fils) and shown in JOD
  with 3 decimals. One shared helper does the conversion.
- Tables (use exact names in app/schema.sql): users, businesses, categories,
  transactions, budgets (business_id, category_id nullable = overall budget,
  budget_month, planned_amount_fils, warning_pct, critical_pct),
  notifications, forecasts.
- Formulas live in app/analytics.py with no web code. Return None instead
  of dividing by zero.
- Forecast: 3-month moving average (default, needs at least 3 months);
  linear trend with 6+ months; pick the lower MAE by one-step back-test;
  range = +/-1 standard deviation of the errors.
  Check: expenses 1,800 / 1,850 / 1,920.5 gives 1,856.833.
- Budget alerts at 75%, 90%, 100%.
- Scope: only what the proposal says. No extra features.

## Folders
run.py, seed.py, requirements.txt, app/__init__.py, app/db.py,
app/schema.sql, app/analytics.py,
app/routes/ (auth, transactions, budgets, dashboard, reports),
app/templates/ (base.html + one page per screen), app/static/, tests/.

## Code style
- Simple, short functions. English comments.
- Parameterized SQL only (never string concatenation).
- Hashed passwords.
- Do not rename tables, files or functions without telling the team.

## How to answer / work
- Say which file the code goes in. Explain each part in 2-3 lines.
- Say how to run and test it.
- Work on a branch named feature/<name>-<task>. Never commit to main.
  A teammate reviews every pull request. main must always run.
