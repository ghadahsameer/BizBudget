"""seed.py must always build a working demo (Phase 5)."""
import sqlite3
from datetime import date

import app.db as db
import seed
from tests.conftest import text


def run_seed():
    seed.seed_database()
    connection = sqlite3.connect(db.DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def test_seed_builds_demo_and_login_works(client):
    connection = run_seed()
    months = [r[0] for r in connection.execute(
        "SELECT DISTINCT substr(txn_date, 1, 7) FROM transactions ORDER BY 1")]
    assert len(months) == 13 and months[-1] == date.today().strftime("%Y-%m")
    assert connection.execute("SELECT COUNT(*) FROM categories WHERE category_key IS NOT NULL").fetchone()[0] == 9
    assert connection.execute("SELECT COUNT(*) FROM notifications").fetchone()[0] >= 1
    future = connection.execute("SELECT COUNT(*) FROM transactions WHERE txn_date > ?",
                                (date.today().isoformat(),)).fetchone()[0]
    assert future == 0
    connection.close()

    page = text(client.post("/login", data={"email": seed.DEMO_EMAIL, "password": seed.DEMO_PASSWORD},
                            follow_redirects=True))
    assert "Demo User" in page


def test_seed_amounts_vary_so_the_forecast_has_a_range(client):
    connection = run_seed()
    sales = {r[0] for r in connection.execute(
        "SELECT t.amount_fils FROM transactions t JOIN categories c ON c.category_id = t.category_id "
        "WHERE c.category_key = 'sales'")}
    assert len(sales) > 10
    connection.close()


def test_seed_is_the_same_every_run(client):
    first = [tuple(r) for r in run_seed().execute("SELECT amount_fils, txn_date FROM transactions ORDER BY txn_date, amount_fils")]
    second = [tuple(r) for r in run_seed().execute("SELECT amount_fils, txn_date FROM transactions ORDER BY txn_date, amount_fils")]
    assert first == second


def test_demo_password_follows_the_rules():
    from app.routes.auth import is_strong_password
    assert is_strong_password(seed.DEMO_PASSWORD)
