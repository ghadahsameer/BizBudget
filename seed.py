"""Fill the database with demo data: python seed.py

WARNING: deletes everything in bizbudget.db first.
The months are counted back from today, so the demo never goes out of date:
12 full months of history, plus the current month.
"""
from datetime import date

from werkzeug.security import generate_password_hash

from app.db import get_db_connection, init_db
from app.routes.budgets import check_alerts
from app.routes.dashboard import add_months

HISTORY_MONTHS = 12

# (category, type, day of month, description)
ENTRIES = [
    ("sales", "income", 1, "Monthly sales"),
    ("services", "income", 2, "Service income"),
    ("rent", "expense", 1, "Shop rent"),
    ("salaries", "expense", 1, "Staff salaries"),
    ("utilities", "expense", 20, "Utility bills"),
    ("supplies", "expense", 25, "Business supplies"),
]

# Small changes from month to month (JOD), so the forecast has a real range.
EXTRA_SALES = [0, 150, 90, 260, 210, 380, 300, 470, 420, 560, 540, 690]
UTILITIES = [210, 230, 260, 240, 220, 250, 290, 300, 260, 230, 240, 270]
SUPPLIES = [330, 360, 340, 390, 370, 420, 380, 450, 410, 470, 430, 500]

# Budgets in JOD for each past month; None = the overall budget.
PAST_BUDGETS = {None: 3800, "rent": 800, "salaries": 2100, "supplies": 420}
# This month the overall budget is below the forecast (about 3,540), so the
# demo shows a forecast-risk alert and a usage warning.
CURRENT_BUDGETS = {None: 3400, "rent": 900, "salaries": 2100, "supplies": 420}


def fils(jod):
    return jod * 1000


def amounts(index):
    """JOD amounts for month number `index` (0 = oldest)."""
    i = index % HISTORY_MONTHS
    return {
        "sales": 4600 + EXTRA_SALES[i],
        "services": 1400 + (i % 3) * 80,
        "rent": 800,
        "salaries": 2000,
        "utilities": UTILITIES[i],
        "supplies": SUPPLIES[i],
    }


def seed_database(today=None):
    today = today or date.today()
    this_month = today.strftime("%Y-%m")
    init_db()
    connection = get_db_connection()

    try:
        # Clear old sample data
        for table in ("notifications", "forecasts", "budgets", "transactions",
                      "categories", "businesses", "users"):
            connection.execute(f"DELETE FROM {table}")  # fixed names, not user input

        user_id = connection.execute(
            "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@bizbudget.com", generate_password_hash("demo1234")),
        ).lastrowid
        business_id = connection.execute(
            "INSERT INTO businesses (user_id, business_name, business_type) VALUES (?, ?, ?)",
            (user_id, "Demo Business", "retail"),
        ).lastrowid

        category_ids = {}
        for key, kind, _, _ in ENTRIES:
            category_ids[key] = connection.execute(
                "INSERT INTO categories (business_id, category_name, category_key, "
                "category_type) VALUES (?, ?, ?, ?)",
                (business_id, key.title(), key, kind),
            ).lastrowid

        for index in range(HISTORY_MONTHS + 1):
            month = add_months(this_month, index - HISTORY_MONTHS)
            current = month == this_month
            values = amounts(index)

            for key, kind, day, description in ENTRIES:
                # This month: only what has already happened.
                if current and day > today.day:
                    continue
                connection.execute(
                    "INSERT INTO transactions (business_id, category_id, txn_type, "
                    "amount_fils, txn_date, description) VALUES (?, ?, ?, ?, ?, ?)",
                    (business_id, category_ids[key], kind, fils(values[key]),
                     f"{month}-{day:02d}", description),
                )

            for key, planned in (CURRENT_BUDGETS if current else PAST_BUDGETS).items():
                connection.execute(
                    "INSERT INTO budgets (business_id, category_id, budget_month, "
                    "planned_amount_fils) VALUES (?, ?, ?, ?)",
                    (business_id, category_ids.get(key), month, fils(planned)),
                )

        connection.commit()
        # Create this month's alerts, the same way the app does.
        check_alerts(connection, business_id, this_month)
        print("Sample data added. Log in with demo@bizbudget.com / demo1234")

    finally:
        connection.close()


if __name__ == "__main__":
    seed_database()
