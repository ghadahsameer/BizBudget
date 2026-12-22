"""Tests for the categories page (Phase 2, Mira)."""
import sqlite3

import pytest

import app.db as db
from app import labels
from tests.conftest import login, register, text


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


def add(client, name, kind="expense"):
    return client.post("/categories", data={"name": name, "category_type": kind},
                       follow_redirects=True)


def test_needs_login(client):
    assert labels.t("LOGIN_REQUIRED") in text(client.get("/categories", follow_redirects=True))


def test_lists_the_9_defaults_in_chosen_language(client):
    setup_user(client)
    page = text(client.get("/categories"))
    assert all(name in page for name in labels.CATEGORY_NAMES["ar"].values())
    client.get("/language/en")
    page = text(client.get("/categories"))
    assert all(name in page for name in labels.CATEGORY_NAMES["en"].values())


def test_add_custom_category(client):
    setup_user(client)
    page = text(add(client, "  حلويات  "))
    assert labels.t("CATEGORY_SAVED") in page and "حلويات" in page
    row = query("SELECT * FROM categories WHERE category_name = 'حلويات'")[0]
    assert row["category_key"] is None and row["category_type"] == "expense"


def test_custom_category_same_name_in_both_languages(client):
    setup_user(client)
    add(client, "Cakes", kind="income")
    client.get("/language/en")
    assert "Cakes" in text(client.get("/categories"))
    client.get("/language/ar")
    assert "Cakes" in text(client.get("/categories"))


def test_custom_category_usable_in_transactions(client):
    setup_user(client)
    add(client, "Cakes", kind="income")
    cat_id = query("SELECT category_id FROM categories WHERE category_name = 'Cakes'")[0][0]
    client.post("/transactions/new", data={"txn_type": "income", "category_id": cat_id,
                "amount": "20", "txn_date": "2026-12-01", "description": ""})
    assert "Cakes" in text(client.get("/transactions?month=2026-12"))


@pytest.mark.parametrize("name, error", [
    ("", "CATEGORY_NAME_REQUIRED"),
    ("   ", "CATEGORY_NAME_REQUIRED"),
    ("x" * 51, "CATEGORY_NAME_TOO_LONG"),
    ("rent", "CATEGORY_NAME_TAKEN"),          # English name of a default, any case
    ("الإيجار", "CATEGORY_NAME_TAKEN"),        # Arabic name of the same default
])
def test_bad_names_rejected(client, name, error):
    setup_user(client)
    page = text(add(client, name))
    assert labels.t(error) in page
    assert len(query("SELECT * FROM categories")) == 9


def test_duplicate_custom_name_rejected(client):
    setup_user(client)
    add(client, "Cakes")
    assert labels.t("CATEGORY_NAME_TAKEN") in text(add(client, "CAKES", kind="income"))


def test_bad_type_rejected(client):
    setup_user(client)
    assert labels.t("TXN_TYPE_REQUIRED") in text(add(client, "Gifts", kind="other"))


def test_rename_default_makes_it_custom(client):
    setup_user(client)
    rent = query("SELECT category_id FROM categories WHERE category_key = 'rent'")[0][0]
    page = text(client.get(f"/categories/{rent}/edit"))
    assert labels.t("CATEGORY_RENAME_DEFAULT_HINT") in page
    client.post(f"/categories/{rent}/edit", data={"name": "Shop rent"})
    row = query("SELECT * FROM categories WHERE category_id = ?", (rent,))[0]
    assert (row["category_name"], row["category_key"]) == ("Shop rent", None)


def test_rename_keeps_own_name_allowed(client):
    setup_user(client)
    add(client, "Cakes")
    cat_id = query("SELECT category_id FROM categories WHERE category_name = 'Cakes'")[0][0]
    page = text(client.post(f"/categories/{cat_id}/edit", data={"name": "cakes"}, follow_redirects=True))
    assert labels.t("CATEGORY_SAVED") in page


def test_rename_to_existing_name_rejected(client):
    setup_user(client)
    add(client, "Cakes")
    cat_id = query("SELECT category_id FROM categories WHERE category_name = 'Cakes'")[0][0]
    page = text(client.post(f"/categories/{cat_id}/edit", data={"name": "Salaries"}))
    assert labels.t("CATEGORY_NAME_TAKEN") in page


def test_other_user_cannot_rename(client):
    setup_user(client, "owner@example.com")
    rent = query("SELECT category_id FROM categories WHERE category_key = 'rent'")[0][0]
    client.get("/logout")
    setup_user(client, "other@example.com")
    assert client.get(f"/categories/{rent}/edit").status_code == 404
    assert client.post(f"/categories/{rent}/edit", data={"name": "Hacked"}).status_code == 404
    assert query("SELECT category_key FROM categories WHERE category_id = ?", (rent,))[0][0] == "rent"
