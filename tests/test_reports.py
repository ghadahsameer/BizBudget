"""Tests for the reports page (Phase 4, Mira)."""
import sqlite3

import app.db as db
from app import labels
from tests.conftest import login, register, text


def setup_user(client, email="owner@example.com"):
    register(client, email=email)
    login(client, email=email)
    client.post("/business", data={"name": "Shop", "type": "retail"})


def category_id(key):
    connection = sqlite3.connect(db.DB_PATH)
    row = connection.execute("SELECT category_id FROM categories WHERE category_key = ? "
                             "ORDER BY category_id DESC", (key,)).fetchone()
    connection.close()
    return row[0]


def add(client, kind, key, amount, date):
    client.post("/transactions/new", data={"txn_type": kind, "category_id": category_id(key),
                                           "amount": amount, "txn_date": date, "description": ""})


def body(page):
    """The page without the navbar and flash messages."""
    return page.split("<h4")[1]


def test_needs_login(client):
    assert labels.t("LOGIN_REQUIRED") in text(client.get("/reports", follow_redirects=True))


def test_empty_month(client):
    setup_user(client)
    page = text(client.get("/reports?month=2026-12"))
    assert labels.t("NO_DATA") in page


def test_totals_and_shares_by_category(client):
    setup_user(client)
    add(client, "expense", "rent", "300", "2026-12-01")
    add(client, "expense", "marketing", "100", "2026-12-02")
    add(client, "expense", "rent", "200", "2026-12-03")     # rent total 500
    add(client, "expense", "rent", "999", "2026-11-03")     # other month: not counted
    add(client, "income", "sales", "1000", "2026-12-04")
    page = body(text(client.get("/reports?month=2026-12")))
    by_category = page.split(labels.t("REPORT_INCOME_VS_EXPENSES"))[0]
    assert "500.000" in by_category and "83%" in by_category   # 500 / 600
    assert "100.000" in by_category and "17%" in by_category
    assert "600.000" in by_category                            # expense total
    assert "999.000" not in by_category
    # biggest first
    assert by_category.index(labels.CATEGORY_NAMES["ar"]["rent"]) < \
        by_category.index(labels.CATEGORY_NAMES["ar"]["marketing"])


def test_twelve_months_income_vs_expenses(client):
    setup_user(client)
    add(client, "income", "sales", "1000", "2026-12-04")
    add(client, "expense", "rent", "400", "2026-12-05")
    add(client, "expense", "rent", "700", "2026-01-05")     # 12th month back: counted
    add(client, "expense", "rent", "50", "2025-12-05")      # 13th month back: not counted
    page = body(text(client.get("/reports?month=2026-12")))
    year = page.split(labels.t("REPORT_INCOME_VS_EXPENSES"))[1]
    assert year.count("<tr>") == 1 + 12                       # header + 12 months
    assert "2026-12" in year and "2026-01" in year and "2025-12" not in year
    assert "600.000" in year                                  # December net
    assert "1,100.000" in year                                # 12-month expenses
    assert "-100.000" in year                                 # 12-month net


def test_custom_category_shown_as_typed(client):
    setup_user(client)
    client.post("/categories", data={"name": "Cakes", "category_type": "income"})
    connection = sqlite3.connect(db.DB_PATH)
    cakes = connection.execute("SELECT category_id FROM categories WHERE category_name = 'Cakes'").fetchone()[0]
    connection.close()
    client.post("/transactions/new", data={"txn_type": "income", "category_id": cakes,
                                           "amount": "20", "txn_date": "2026-12-01", "description": ""})
    assert "Cakes" in text(client.get("/reports?month=2026-12"))


def test_report_in_english(client):
    client.get("/language/en")
    setup_user(client)
    add(client, "expense", "rent", "50", "2026-12-01")
    page = text(client.get("/reports?month=2026-12"))
    assert labels.t("REPORTS_TITLE", "en") in page and "Rent" in page and 'dir="ltr"' in page


def test_other_user_sees_only_own_data(client):
    setup_user(client, "owner@example.com")
    add(client, "expense", "rent", "123.456", "2026-12-01")
    client.get("/logout")
    setup_user(client, "other@example.com")
    assert "123.456" not in text(client.get("/reports?month=2026-12"))
