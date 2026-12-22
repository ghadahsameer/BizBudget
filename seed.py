
from werkzeug.security import generate_password_hash

from app.db import get_db_connection, init_db


def seed_database():
    init_db()
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        # Clear old sample data
        cursor.execute("DELETE FROM notifications")
        cursor.execute("DELETE FROM forecasts")
        cursor.execute("DELETE FROM budgets")
        cursor.execute("DELETE FROM transactions")
        cursor.execute("DELETE FROM categories")
        cursor.execute("DELETE FROM businesses")
        cursor.execute("DELETE FROM users")

        # Create test user
        cursor.execute("""
            INSERT INTO users (full_name, email, password_hash)
            VALUES (?, ?, ?)
        """, (
            "Demo User",
            "demo@bizbudget.com",
            generate_password_hash("demo1234")
        ))

        user_id = cursor.lastrowid

        # Create business
        cursor.execute("""
            INSERT INTO businesses (user_id, business_name, business_type)
            VALUES (?, ?, ?)
        """, (user_id, "Demo Business", "retail"))

        business_id = cursor.lastrowid

        # Create categories
        categories = [
            ("Sales", "income"),
            ("Services", "income"),
            ("Rent", "expense"),
            ("Salaries", "expense"),
            ("Utilities", "expense"),
            ("Supplies", "expense")
        ]

        category_ids = {}

        for category_name, category_type in categories:
            cursor.execute("""
                INSERT INTO categories
                (business_id, category_name, category_key, category_type)
                VALUES (?, ?, ?, ?)
            """, (business_id, category_name, category_name.lower(), category_type))

            category_ids[category_name] = cursor.lastrowid

        # Create transactions for 12 months
        months = [
            "2025-12", "2026-01", "2026-02", "2026-03",
            "2026-04", "2026-05", "2026-06", "2026-07",
            "2026-08", "2026-09", "2026-10", "2026-11"
        ]

        for month in months:
            transactions = [
                ("Sales", "income", 5_000_000, 5, "Monthly sales"),
                ("Services", "income", 1_500_000, 10, "Service income"),
                ("Rent", "expense", 800_000, 12, "Shop rent"),
                ("Salaries", "expense", 2_000_000, 15, "Staff salaries"),
                ("Utilities", "expense", 250_000, 20, "Utility bills"),
                ("Supplies", "expense", 400_000, 25, "Business supplies")
            ]

            for category, txn_type, amount, day, description in transactions:
                cursor.execute("""
                    INSERT INTO transactions
                    (business_id, category_id, txn_type,
                     amount_fils, txn_date, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    business_id,
                    category_ids[category],
                    txn_type,
                    amount,
                    f"{month}-{day:02d}",
                    description
                ))

            # Create one overall budget for each month
            cursor.execute("""
                INSERT INTO budgets
                (business_id, category_id, budget_month, planned_amount_fils)
                VALUES (?, NULL, ?, ?)
            """, (business_id, month, 4_000_000))

        connection.commit()
        print("Sample data added successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    seed_database()
