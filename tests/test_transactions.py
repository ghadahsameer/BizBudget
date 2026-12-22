"""Tests for the transactions pages (Phase 2)."""
import sqlite3

import pytest

import app.db as db
from app import labels
from tests.conftest import login, register, text


def setup_user(client, email="owner@example.com"):
    """Register, log in and create a business (with the 9 default categories)."""
    register(client, email=email)
    login(client, email=email)
    client.post("/business", data={"name": "Shop", "type": "retail"})


def category_id(key):
    connection = sqlite3.connect(db.DB_PATH)
    row = connection.execute(
        "SELECT category_id FROM categories WHERE category_key = ? ORDER BY category_id DESC",
        (key,),
    ).fetchone()
    connection.close()
    return row[0]


def all_transactions():
    connection = sqlite3.connect(db.DB_PATH)
    connection.row_factory = sqlite3.Row
    rows = connection.execute("SELECT * FROM transactions ORDER BY transaction_id").fetchall()
    connection.close()
    return rows


def add(client, **overrides):
    form = {"txn_type": "expense", "category_id": category_id("rent"), "amount": "250.5",
            "txn_date": "2026-12-05", "description": "December rent"}
    form.update(overrides)
    return client.post("/transactions/new", data=form, follow_redirects=True)


# ---- access ----

def test_needs_login(client):
    assert labels.t("LOGIN_REQUIRED") in text(client.get("/transactions", follow_redirects=True))


def test_needs_a_business_first(client):
    register(client)
    login(client)
    page = text(client.get("/transactions", follow_redirects=True))
    assert labels.t("BUSINESS_SETUP_FIRST") in page


# ---- add ----

def test_add_saves_amount_in_fils(client):
    setup_user(client)
    page = text(add(client))
    assert labels.t("TXN_SAVED") in page
    rows = all_transactions()
    assert len(rows) == 1
    assert rows[0]["amount_fils"] == 250500
    assert rows[0]["txn_type"] == "expense"


def test_list_shows_amount_category_and_totals(client):
    setup_user(client)
    add(client)                                                   # expense 250.500
    add(client, txn_type="income", category_id=category_id("sales"), amount="1000")
    page = text(client.get("/transactions?month=2026-12"))
    assert "250.500" in page
    assert "1,000.000" in page                                   # income total
    assert "749.500" in page                                     # net = 1000 - 250.5
    assert labels.CATEGORY_NAMES["ar"]["rent"] in page


@pytest.mark.parametrize("overrides, error", [
    ({"txn_type": "gift"}, "TXN_TYPE_REQUIRED"),
    ({"amount": "abc"}, "TXN_AMOUNT_INVALID"),
    ({"amount": "-5"}, "TXN_AMOUNT_INVALID"),
    ({"amount": "1.2345"}, "TXN_AMOUNT_INVALID"),
    ({"txn_date": "2026-13-40"}, "TXN_DATE_INVALID"),
    ({"description": "x" * 201}, "TXN_DESCRIPTION_TOO_LONG"),
])
def test_add_rejects_bad_input(client, overrides, error):
    setup_user(client)
    page = text(add(client, **overrides))
    assert labels.t(error) in page
    assert all_transactions() == []


def test_category_must_match_type(client):
    setup_user(client)
    # "sales" is an income category, so it can't be used for an expense.
    page = text(add(client, txn_type="expense", category_id=category_id("sales")))
    assert labels.t("TXN_CATEGORY_INVALID") in page
    assert all_transactions() == []


def test_form_keeps_typed_values_after_error(client):
    setup_user(client)
    page = text(add(client, amount="abc", description="Keep me"))
    assert 'value="Keep me"' in page


# ---- month filter ----

def test_month_filter(client):
    setup_user(client)
    add(client, txn_date="2026-11-10", description="November one")
    add(client, txn_date="2026-12-10", description="December one")
    page = text(client.get("/transactions?month=2026-11"))
    assert "November one" in page and "December one" not in page


def test_empty_month_message(client):
    setup_user(client)
    assert labels.t("TXN_NONE") in text(client.get("/transactions?month=2020-01"))


# ---- edit / delete ----

def test_edit(client):
    setup_user(client)
    add(client)
    txn_id = all_transactions()[0]["transaction_id"]
    assert 'value="250.500"' in text(client.get(f"/transactions/{txn_id}/edit"))

    client.post(f"/transactions/{txn_id}/edit", data={
        "txn_type": "expense", "category_id": category_id("utilities"), "amount": "40",
        "txn_date": "2026-12-06", "description": "Electricity"}, follow_redirects=True)
    row = all_transactions()[0]
    assert (row["amount_fils"], row["description"]) == (40000, "Electricity")


def test_delete(client):
    setup_user(client)
    add(client)
    txn_id = all_transactions()[0]["transaction_id"]
    page = text(client.post(f"/transactions/{txn_id}/delete", follow_redirects=True))
    assert labels.t("TXN_DELETED") in page
    assert all_transactions() == []


def test_delete_needs_post(client):
    setup_user(client)
    add(client)
    txn_id = all_transactions()[0]["transaction_id"]
    assert client.get(f"/transactions/{txn_id}/delete").status_code == 405
    assert len(all_transactions()) == 1


# ---- security: other users can't touch your transactions ----

def test_other_user_cannot_see_edit_or_delete(client):
    setup_user(client, email="owner@example.com")
    add(client, description="Private note")
    txn_id = all_transactions()[0]["transaction_id"]
    client.get("/logout")

    setup_user(client, email="other@example.com")
    assert "Private note" not in text(client.get("/transactions?month=2026-12"))
    assert client.get(f"/transactions/{txn_id}/edit").status_code == 404
    assert client.post(f"/transactions/{txn_id}/delete").status_code == 404
    assert len(all_transactions()) == 1


def test_cannot_use_another_business_category(client):
    setup_user(client, email="owner@example.com")
    owner_rent = category_id("rent")
    client.get("/logout")
    setup_user(client, email="other@example.com")
    page = text(add(client, category_id=owner_rent))
    assert labels.t("TXN_CATEGORY_INVALID") in page


# ---- English ----

def test_transactions_page_in_english(client):
    client.get("/language/en")
    setup_user(client)
    add(client)
    page = text(client.get("/transactions?month=2026-12"))
    assert labels.t("TXN_PAGE_TITLE", "en") in page
    assert labels.CATEGORY_NAMES["en"]["rent"] in page
    assert 'dir="ltr"' in page
