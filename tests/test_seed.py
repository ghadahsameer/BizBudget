"""Tests for the demo data."""
from datetime import date

from seed import seed_database
from tests.conftest import login, text
from tests.test_dashboard import query


def test_seed_gives_a_ready_demo(client):
    seed_database()
    seed_database()  # running twice must not duplicate anything
    assert len(query("SELECT * FROM users")) == 1
    months = query("SELECT DISTINCT substr(txn_date, 1, 7) FROM transactions")
    assert len(months) == 13
    today = date.today().isoformat()
    assert query("SELECT * FROM transactions WHERE txn_date > ?", (today,)) == []
    kinds = {r[0] for r in query("SELECT notif_type FROM notifications")}
    assert "forecast_risk" in kinds and "warning" in kinds
    login(client, "demo@bizbudget.com", "demo1234")
    assert "Demo Business" in text(client.get("/dashboard"))


def test_seed_works_on_the_first_day_of_a_month(client):
    seed_database(today=date(2027, 1, 1))
    assert query("SELECT * FROM transactions WHERE txn_date > '2027-01-01'") == []
    assert len(query("SELECT * FROM budgets WHERE budget_month = '2027-01'")) == 4
