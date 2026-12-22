"""Tests for budgets and budget alerts (Phase 3)."""
import sqlite3

import pytest

import app.db as db
from app import labels
from tests.conftest import login, register, text

MONTH = "2026-12"


def setup_user(client, email="owner@example.com"):
    register(client, email=email)
    login(client, email=email)
    client.post("/business", data={"name": "Shop", "type": "retail"})


def query(sql, args=()):
    connection = sqlite3.connect(db.DB_PATH)
    connection.row_factory = sqlite3.Row
    rows = connection.execute(sql, args).fetchall()
    connection.close()
    return rows


def category_id(key):
    return query("SELECT category_id FROM categories WHERE category_key = ? "
                 "ORDER BY category_id DESC", (key,))[0][0]


def add_budget(client, amount="1000", category="", month=MONTH):
    return client.post("/budgets/new", data={"category_id": category, "budget_month": month,
                                             "amount": amount}, follow_redirects=True)


def spend(client, amount, key="rent", date=f"{MONTH}-10"):
    return client.post("/transactions/new", data={
        "txn_type": "expense", "category_id": category_id(key), "amount": amount,
        "txn_date": date, "description": ""}, follow_redirects=True)


def notifications():
    return [r["notif_type"] for r in query("SELECT notif_type FROM notifications ORDER BY notification_id")]


# ---- budgets pages ----

def test_needs_login(client):
    assert labels.t("LOGIN_REQUIRED") in text(client.get("/budgets", follow_redirects=True))


def test_add_overall_budget(client):
    setup_user(client)
    page = text(add_budget(client, amount="1,000.5"))
    assert labels.t("BUDGET_SAVED") in page
    row = query("SELECT * FROM budgets")[0]
    assert row["category_id"] is None and row["planned_amount_fils"] == 1_000_500
    assert labels.t("BUDGET_OVERALL") in page


def test_category_budget_counts_only_its_category(client):
    setup_user(client)
    add_budget(client, amount="100", category=category_id("rent"))
    spend(client, "40", key="rent")
    spend(client, "500", key="marketing")         # other category: not counted
    page = text(client.get(f"/budgets?month={MONTH}"))
    assert "40.000" in page and "60.000" in page  # spent, remaining
    assert labels.CATEGORY_NAMES["ar"]["rent"] in page


def test_overall_budget_counts_all_expenses_not_income(client):
    setup_user(client)
    add_budget(client, amount="1000")
    spend(client, "100", key="rent")
    spend(client, "200", key="marketing")
    client.post("/transactions/new", data={"txn_type": "income", "category_id": category_id("sales"),
                "amount": "5000", "txn_date": f"{MONTH}-11", "description": ""})
    page = text(client.get(f"/budgets?month={MONTH}"))
    assert "300.000" in page and "700.000" in page


def test_one_budget_per_category_per_month(client):
    setup_user(client)
    add_budget(client)
    page = text(add_budget(client, amount="50"))
    assert labels.t("BUDGET_DUPLICATE") in page
    assert len(query("SELECT * FROM budgets")) == 1


@pytest.mark.parametrize("form, error", [
    ({"amount": "abc"}, "TXN_AMOUNT_INVALID"),
    ({"amount": "0"}, "TXN_AMOUNT_INVALID"),
    ({"month": "2026-13"}, "BUDGET_MONTH_INVALID"),
])
def test_bad_input(client, form, error):
    setup_user(client)
    page = text(add_budget(client, **form))
    assert labels.t(error) in page
    assert query("SELECT * FROM budgets") == []


def test_income_category_not_allowed(client):
    setup_user(client)
    page = text(add_budget(client, category=category_id("sales")))
    assert labels.t("BUDGET_CATEGORY_INVALID") in page


def test_edit_and_delete(client):
    setup_user(client)
    add_budget(client)
    budget_id = query("SELECT budget_id FROM budgets")[0][0]
    client.post(f"/budgets/{budget_id}/edit",
                data={"category_id": "", "budget_month": MONTH, "amount": "2000"})
    assert query("SELECT planned_amount_fils FROM budgets")[0][0] == 2_000_000
    spend(client, "1900")                      # creates a notification
    page = text(client.post(f"/budgets/{budget_id}/delete", follow_redirects=True))
    assert labels.t("BUDGET_DELETED") in page
    assert query("SELECT * FROM budgets") == [] and notifications() == []


def test_other_user_cannot_touch_budget(client):
    setup_user(client, "owner@example.com")
    add_budget(client)
    budget_id = query("SELECT budget_id FROM budgets")[0][0]
    client.get("/logout")
    setup_user(client, "other@example.com")
    assert labels.t("BUDGET_OVERALL") not in text(client.get(f"/budgets?month={MONTH}"))
    assert client.get(f"/budgets/{budget_id}/edit").status_code == 404
    assert client.post(f"/budgets/{budget_id}/delete").status_code == 404
    assert len(query("SELECT * FROM budgets")) == 1


# ---- alerts ----

def test_alerts_at_75_90_100_once_each(client):
    setup_user(client)
    add_budget(client, amount="1000")
    spend(client, "700")                       # 70%: nothing
    assert notifications() == []
    page = text(spend(client, "50"))           # 75%
    assert notifications() == ["warning"]
    assert "75" in page and labels.t("BUDGET_OVERALL") in page
    spend(client, "1")                         # still 75%+: no repeat
    assert notifications() == ["warning"]
    spend(client, "150")                       # 90.1%
    assert notifications() == ["warning", "critical"]
    spend(client, "100")                       # 100.1%
    assert notifications() == ["warning", "critical", "exceeded"]


def test_jump_straight_over_budget_saves_only_exceeded(client):
    setup_user(client)
    add_budget(client, amount="100")
    spend(client, "150")
    assert notifications() == ["exceeded"]


def test_saving_a_budget_already_over_alerts(client):
    setup_user(client)
    spend(client, "80")
    page = text(add_budget(client, amount="100"))   # 80% already used
    assert notifications() == ["warning"]
    assert labels.alert_text({"category_id": None, "budget_month": MONTH, "warning_pct": 75,
                              "critical_pct": 90}, "warning") in page


def test_alert_message_saved_and_shown_in_both_languages(client):
    setup_user(client)
    add_budget(client, amount="100", category=category_id("rent"))
    client.get("/language/en")
    page = text(spend(client, "100"))
    assert f"“Rent” for {MONTH} is over budget" in page
    row = query("SELECT * FROM notifications")[0]
    assert "over budget" in row["message"] and row["is_read"] == 0


def test_budgets_page_in_english(client):
    client.get("/language/en")
    setup_user(client)
    add_budget(client, amount="100")
    spend(client, "95")
    page = text(client.get(f"/budgets?month={MONTH}"))
    assert labels.t("BUDGET_PAGE_TITLE", "en") in page
    assert labels.t("STATUS_CRITICAL", "en") in page
