# BizBudget — Implementation Plan

> Status: **DRAFT — needs team approval** (Lujain, Ghadah, Mira) before anyone codes from it.
> Written 22 December 2026 from: `CLAUDE.md`, the team guide, and the code that is actually in `main`.
> If this plan and the proposal disagree, **the proposal wins** — fix the plan.

## Where we are

| Area | Files | Status |
|---|---|---|
| Database (7 tables) | `app/schema.sql`, `app/db.py` | ✅ In `main` (PR #1) |
| Sample data (12 months) | `seed.py` | ✅ In `main` (PR #1) |
| Layout: RTL base page, navbar, flash messages, Arabic labels | `run.py`, `app/__init__.py`, `app/templates/base.html`, `app/labels.py` | ✅ In `main` (PR #2) |
| Register / login / logout + `login_required` | `app/routes/auth.py`, `login.html`, `register.html` | ✅ In `main` (PR #3); email + strong password rules added in Phase 1 |
| Business setup + 9 default categories | `app/routes/business.py` | ✅ Phase 1 Step 2 (branch `feature/lujain-phase1`) |
| Money helper (fils ↔ JOD) | `app/money.py`, `jod` filter | ✅ Phase 1 Step 4 |
| Tests | `tests/` (pytest 9.1.1) | ✅ Phase 1 Step 6 — 64 passing |
| Transactions, categories page, budgets, alerts, notifications, reports, forecast, dashboard | — | ❌ Not started |

## Rules every step follows (from CLAUDE.md)

- Arabic pages, `<html lang="ar" dir="rtl">`, Bootstrap 5 RTL. Python messages come from `app/labels.py`.
- Money stored as integer **fils**, shown as JOD with 3 decimals, through **one** helper.
- Parameterized SQL only (`?`). Hashed passwords. English code comments.
- Formulas in `app/analytics.py`, no web code, return `None` instead of dividing by zero.
- Exact table names from `app/schema.sql`. No renames without telling the team.
- One branch per task, `feature/<name>-<task>`, pull request + 1 approval, `main` always runs.
- No features outside the proposal.

---

## Phase 1 — Foundation (owner: Lujain, branch `feature/lujain-phase1`)

Goal: a clean, tested base that every later page builds on.

### Step 1 — This plan
Add `docs/IMPLEMENTATION_PLAN.md`. Team reads and approves it.

### Step 2 — Business setup in the real app (no new behaviour)
Move the business setup from the old prototype `appFirst.py` into the real app, **keeping its behaviour**:
- New Blueprint `app/routes/business.py` with route `/business` (create + edit), protected by `@login_required`.
- On first save, create the **9 default categories** the prototype creates:
  expense: Rent, Salaries, Utilities, Supplies, Marketing, Other expenses — income: Sales, Services, Other income
  (shown and stored in Arabic, see Step 5).
- After login, a user with no business is sent to `/business`; otherwise to the home page.
- Use the real column names: `business_name`, `business_type`, `category_name`, `category_type`, `user_id`.
- Delete `appFirst.py` (it no longer runs and uses old column names).
- **Check:** register → login → redirected to business setup → save → 9 categories exist → edit works.

### Step 3 — Schema fixes (database changes)
Tables that change — **everyone deletes `bizbudget.db` and runs `python seed.py` after merging**:

| Table | Change | Why |
|---|---|---|
| businesses | `user_id` becomes `UNIQUE` | one business per user (the app assumes this) |
| categories | `CHECK (category_type IN ('income','expense'))` | stop invalid types |
| transactions | `CHECK (txn_type IN ('income','expense'))` | stop invalid types |
| budgets | unique index on `(business_id, IFNULL(category_id, 0), budget_month)` | no duplicate budget for the same month (works for the overall budget too) |
| budgets | `CHECK` warning_pct < critical_pct, both between 1 and 100 | alert levels must make sense |

No table or column is renamed. `seed.py` is updated to use `'retail'` (the key from `labels.BUSINESS_TYPES`).
- **Check:** delete `bizbudget.db`, run `python seed.py` → no errors; demo user still logs in.

### Step 4 — Money helper
New file `app/money.py` (the **one** helper):
- `to_fils(text)` — `"12.5"` → `12500`; empty, negative, non-numeric or more than 3 decimals → `None`.
- `format_jod(fils)` — `1234500` → `"1,234.500"`.
- Registered in `create_app()` as a Jinja filter `jod`, so pages write `{{ amount_fils | jod }}`.
- **Check:** unit tests in Step 6.

### Step 5 — Arabic / RTL pass
- Every page extends `base.html` (Arabic, `dir="rtl"`, Bootstrap 5 RTL).
- All Python messages come from `labels.py`; default category names in Arabic in `labels.py`.
- Any amount on any page goes through `jod`.
- **Check:** open every page; no English text visible to the user.

### Step 6 — Tests and pinned requirements
- Add `pytest` (pinned) to `requirements.txt`.
- `tests/conftest.py` — test app using a temporary database (never touches `bizbudget.db`).
- `tests/test_money.py` — `to_fils` / `format_jod`, including edge cases.
- `tests/test_auth.py` — register, duplicate email, wrong password, login, logout, `login_required`, business setup creates 9 categories.
- **Check:** `python -m pytest` → all pass.

**Phase 1 is done when:** `python run.py` works; register, login, logout and business setup work; every page is Arabic RTL; a fresh database builds with no errors; `python -m pytest` passes.

---

## Phase 1.5 — Arabic and English (owner: Lujain, branch `feature/lujain-english`)
- `app/labels.py`: every text in `TEXT["ar"]` and `TEXT["en"]`; `t("KEY")` picks the user's language (session, default Arabic).
- `/language/<ar|en>` switches the whole site and returns to the same page; the choice survives login and logout.
- `base.html`: `lang`/`dir` and the RTL or LTR Bootstrap file follow the language; navbar link to switch.
- Database: new nullable column `categories.category_key` (no renames). The 9 defaults are saved with a key and shown with `category_name(row)` in the chosen language; user-made categories show as typed.
- **Rule for every later page:** no hard-coded text — add each sentence to both languages in `labels.py`.
- Everyone deletes `bizbudget.db` and runs `seed.py` after merging.

## Phase 2 — Transactions and categories
- ✅ Transactions: add / list (by month, with income / expense / net totals) / edit / delete. Amounts through `to_fils` and `jod`. Only the owner's business is visible. *(Lujain, branch `feature/lujain-transactions`)*
- ✅ Categories page `/categories`: list (expenses / income), add, rename. No delete (transactions and budgets point to categories). Renaming a default makes it a custom name (`category_key` = NULL). No duplicate names in a business, any case, including a default's Arabic and English names. *(Mira, branch `feature/mira-categories`)*

## Phase 3 — Budgets and alerts
- ✅ Budgets per month: overall or per expense category; planned / spent / remaining with a progress bar. *(Lujain, branch `feature/lujain-budgets`)*
- ✅ Alert logic: `app/analytics.py` (`percent_used`, `alert_level`) + `budgets.check_alerts()`. Runs after every budget save and every transaction add/edit; saves each level (75 / 90 / 100%) once per budget in `notifications` (`notif_type` = warning / critical / exceeded) and flashes it. *(Lujain)*
- ✅ Notifications page `/notifications` ("Alerts"): all alerts, unread first then newest, text in the user's language; "mark as read" and "mark all as read" (POST); unread count badge in the navbar. *(Mira, branch `feature/mira-notifications`, built on `feature/mira-categories`)* Show the text with `labels.alert_text(row, row["notif_type"])` so it follows the language (join notifications → budgets → categories). Deleting a budget deletes its notifications.

## Phase 4 — Forecast and reports
- ✅ `app/analytics.py`: 3-month moving average (3+ months), linear trend (6+ months), pick lower MAE by one-step back-test (both methods tested on the same months; tie keeps the moving average), range ±1 std of errors (never below 0). Test: 1,800 / 1,850 / 1,920.5 → 1,856.833 ✅. A month with no transactions counts as 0. Saved in `forecasts` (one row per business, month and kind). *(Lujain, branch `feature/lujain-forecast-dashboard`)*
- ✅ Reports page `/reports?month=YYYY-MM`: totals by category for the month (expenses and income, biggest first, % share, total) and income vs expenses for the 12 months ending at that month (net per month + totals row; click a month to open it). *(Mira, branch `feature/mira-reports`, built on `feature/mira-notifications`)*

## Phase 5 — Dashboard and finishing
- ✅ Dashboard `/dashboard?month=YYYY-MM` (home page after login): income, expenses, profit, forecast with range, budget bars, latest 5 unread alerts, Chart.js charts (income vs expenses for 6 months; expenses by category). *(Lujain)*
- ✅ Demo data (`seed.py`): 9 default categories, last 12 months + this month up to today, amounts that vary (fixed random seed, same every run), overall + 3 category budgets, real alerts. Demo login `demo@bizbudget.com` / `Demo@1234`. *(Ghadah, branch `feature/ghadah-finishing`)*
- ✅ Final text review: alert sentences fixed for masculine/feminine names, clearer button and titles, welcome page with log in / register buttons. *(Ghadah)*
- ✅ README with features, forecast method, run instructions (English + Arabic) and project structure. *(Ghadah)*

## Open decisions (team must confirm)
0. ~~English as a second language~~ — **approved by the team (22 Dec)**, done in Phase 1.5.
1. Business setup lives in its own Blueprint `app/routes/business.py` (not inside `auth.py`).
2. One business per user (Step 3 makes this a database rule).
3. Default category names stored in Arabic.
4. Phase 1 is done by Lujain, although business setup was Ghadah's and the database fixes were Mira's in the team guide — Ghadah and Mira review those parts.
