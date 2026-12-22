"""Fill the database with demo data for the presentation.

Run:  py seed.py      (deletes ALL data first, then adds the demo)
Login: demo@bizbudget.com / Demo@1234

- The 9 default categories, like a real new business.
- The last 12 full months + the current month up to today, so the
  dashboard, forecast and reports always have data.
- Amounts change a little each month (fixed random seed = the same every
  run), so the forecast shows a range.
- Budgets: overall every month + 3 category budgets this month, and the
  alerts they trigger.
"""
import random
from datetime import date

from werkzeug.security import generate_password_hash

from app import labels
from app.db import get_db_connection, init_db
from app.routes.budgets import check_alerts
from app.routes.dashboard import add_months

DEMO_EMAIL = "demo@bizbudget.com"
DEMO_PASSWORD = "Demo@1234"   # follows the strong-password rule
HISTORY_MONTHS = 12


def jod(amount):
    """JOD (float) -> fils (int)."""
    return round(amount * 1000)


def month_transactions(rng, index, month_number):
    """The demo transactions of one month: (category_key, type, fils, day, description).
    `index` = 0 for the oldest month; `month_number` = 1..12 (for seasons)."""
    summer_or_winter = month_number in (1, 2, 7, 8, 12)
    rows = [
        # Income: sales grow about 40 JOD a month, with ups and downs.
        ("sales", "income", jod(4800 + 40 * index + rng.uniform(-350, 350)), 5, "Monthly sales"),
        ("services", "income", jod(1400 + rng.uniform(-250, 250)), 10, "Service income"),
        # Fixed expenses
        ("rent", "expense", jod(800), 1, "Shop rent"),
        ("salaries", "expense", jod(2000 if index < 6 else 2100), 15, "Staff salaries"),
        # Expenses that change
        ("utilities", "expense", jod((300 if summer_or_winter else 210) + rng.uniform(-25, 25)), 20, "Electricity and water"),
        ("supplies", "expense", jod(rng.uniform(330, 480)), 8, "Shop supplies"),
    ]
    if index % 3 != 1:                          # marketing in 2 of every 3 months
        rows.append(("marketing", "expense", jod(rng.uniform(120, 260)), 3, "Social media ads"))
    if rng.random() < 0.4:
        rows.append(("other_expenses", "expense", jod(rng.uniform(40, 150)), 18, "Repairs"))
    if rng.random() < 0.3:
        rows.append(("other_income", "income", jod(rng.uniform(100, 300)), 22, "Old equipment sold"))
    return rows


def seed_database():
    init_db()
    rng = random.Random(2026)   # fixed seed: same demo every run
    today = date.today()
    this_month = today.strftime("%Y-%m")
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        # Clear old data (children first, because of the foreign keys)
        cursor.execute("DELETE FROM notifications")
        cursor.execute("DELETE FROM forecasts")
        cursor.execute("DELETE FROM budgets")
        cursor.execute("DELETE FROM transactions")
        cursor.execute("DELETE FROM categories")
        cursor.execute("DELETE FROM businesses")
        cursor.execute("DELETE FROM users")

        # Demo user and business
        cursor.execute(
            "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", DEMO_EMAIL, generate_password_hash(DEMO_PASSWORD)),
        )
        cursor.execute(
            "INSERT INTO businesses (user_id, business_name, business_type) VALUES (?, ?, ?)",
            (cursor.lastrowid, "Demo Business", "retail"),
        )
        business_id = cursor.lastrowid

        # The 9 default categories, saved the same way as business setup does
        category_ids = {}
        for key, category_type in labels.DEFAULT_CATEGORIES:
            cursor.execute(
                "INSERT INTO categories (business_id, category_name, category_key, category_type) "
                "VALUES (?, ?, ?, ?)",
                (business_id, labels.CATEGORY_NAMES["ar"][key], key, category_type),
            )
            category_ids[key] = cursor.lastrowid

        # 12 full months + the current month (only days up to today)
        months = [add_months(this_month, -n) for n in range(HISTORY_MONTHS, -1, -1)]
        for index, month in enumerate(months):
            for key, txn_type, amount, day, description in month_transactions(
                    rng, index, int(month[5:])):
                if month == this_month and day > today.day:
                    continue   # no transactions in the future
                cursor.execute(
                    "INSERT INTO transactions (business_id, category_id, txn_type, amount_fils, "
                    "txn_date, description) VALUES (?, ?, ?, ?, ?, ?)",
                    (business_id, category_ids[key], txn_type, amount,
                     f"{month}-{day:02d}", description),
                )
            # Overall budget every month
            cursor.execute(
                "INSERT INTO budgets (business_id, category_id, budget_month, planned_amount_fils) "
                "VALUES (?, NULL, ?, ?)",
                (business_id, month, jod(4000)),
            )

        # Category budgets this month (so the budgets page has several cards)
        for key, planned in (("marketing", 150), ("utilities", 350), ("supplies", 500)):
            cursor.execute(
                "INSERT INTO budgets (business_id, category_id, budget_month, planned_amount_fils) "
                "VALUES (?, ?, ?, ?)",
                (business_id, category_ids[key], this_month, jod(planned)),
            )
        connection.commit()

        # Alerts for last month and this month, made by the real alert code
        for month in (add_months(this_month, -1), this_month):
            check_alerts(connection, business_id, month)

        print("Sample data added successfully!")
        print(f"Login: {DEMO_EMAIL} / {DEMO_PASSWORD}")

    finally:
        connection.close()


if __name__ == "__main__":
    seed_database()
