# BizBudget

A web budgeting app for **small and home businesses in Jordan**.
Record income and expenses, set monthly budgets, get alerts at 75%, 90% and 100%,
and see a forecast for the month. Arabic (default) and English.

Graduation project, Yarmouk University.
Team: Ghadah, Lujain and Mira (add full names before submitting).

---

## Features

| Page | What it does |
|---|---|
| **Register / Log in** | Email format check, strong passwords (uppercase, lowercase, number, special character), hashed passwords |
| **Business details** | Business name and type; 9 default categories are created automatically |
| **Dashboard** | The month's income, expenses and net profit; forecast; 2 charts; budget bars; latest alerts |
| **Transactions** | Add, edit, delete income and expenses; list by month with totals |
| **Budgets** | Monthly budget, overall or per expense category, with a coloured progress bar |
| **Alerts** | Budget alerts at 75%, 90% and 100%; mark as read; unread count in the navbar |
| **Categories** | List, add and rename categories |
| **Reports** | Totals by category for a month; income vs expenses for 12 months |
| **Arabic / English** | One click in the navbar switches the whole site (right-to-left / left-to-right) |

### Forecast (how it works)
- Fewer than 3 months of data: no forecast.
- 3 or more months: **3-month moving average**.
- 6 or more months: a **linear trend** is also tried. Both are back-tested one month at a
  time on past months, and the one with the lower **MAE** (mean absolute error) is used.
- Range: forecast ± 1 standard deviation of the back-test errors.
- Check: expenses 1,800 / 1,850 / 1,920.5 JOD → forecast **1,856.833 JOD**.

### Money
Amounts are stored as whole **fils** (1 JOD = 1,000 fils) and shown in JOD with 3 decimals,
so there are no rounding errors.

---

## Built with
Python 3, Flask, SQLite (no ORM), Jinja templates, Bootstrap 5 (RTL + LTR), Chart.js, NumPy, pytest.

---

## How to run (Windows)

You need **Python 3** and **Git**. On Windows use `py`; on Mac or Linux use `python3`.

**1. Get the code** (first time only)
```bash
git clone https://github.com/ghadahsameer/BizBudget.git
cd BizBudget
```

**2. Install the libraries** (first time only)
```bash
py -m pip install -r requirements.txt
```

**3. Add the demo data** (deletes all data in the app first)
```bash
py seed.py
```

**4. Start the app**
```bash
py run.py
```
Open **http://127.0.0.1:5000** in your browser. Stop the app with **Ctrl + C**.

**Demo login:** `demo@bizbudget.com` / `Demo@1234`

**Run the tests**
```bash
py -m pytest
```

> After a database change (the team will say so), delete `bizbudget.db` and run `py seed.py` again.

---

## طريقة التشغيل (بالعربي)

1. نزّل المشروع: `git clone https://github.com/ghadahsameer/BizBudget.git` ثم `cd BizBudget`
2. ثبّت المكتبات: `py -m pip install -r requirements.txt`
3. أضف البيانات التجريبية: `py seed.py`
4. شغّل الموقع: `py run.py` ثم افتح **http://127.0.0.1:5000**
5. سجّل الدخول بـ `demo@bizbudget.com` وكلمة المرور `Demo@1234`

لتشغيل الاختبارات: `py -m pytest`

---

## Project structure

```
run.py                  start the app
seed.py                 demo data
requirements.txt        libraries
app/
  __init__.py           creates the app, language switch, error pages
  db.py                 database connection
  schema.sql            the 7 tables
  labels.py             all text, in Arabic and English
  money.py              JOD <-> fils
  analytics.py          formulas only: budget %, alerts, forecast
  routes/               one file per part: auth, business, transactions,
                        budgets, dashboard, categories, notifications, reports
  templates/            one HTML page per screen (base.html = shared layout)
tests/                  pytest tests (one file per part)
docs/
  IMPLEMENTATION_PLAN.md  the build plan and decisions
```

### Database tables
`users`, `businesses`, `categories`, `transactions`, `budgets`, `notifications`, `forecasts`
(see `app/schema.sql`).
