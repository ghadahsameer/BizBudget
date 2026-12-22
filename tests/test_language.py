"""Tests for switching the whole site between Arabic and English."""
import sqlite3

import pytest

import app.db as db
from app import labels
from tests.conftest import login, register, text


def test_every_text_exists_in_both_languages():
    assert set(labels.TEXT["ar"]) == set(labels.TEXT["en"])
    assert set(labels.BUSINESS_TYPES["ar"]) == set(labels.BUSINESS_TYPES["en"])
    keys = {key for key, _ in labels.DEFAULT_CATEGORIES}
    assert set(labels.CATEGORY_NAMES["ar"]) == keys == set(labels.CATEGORY_NAMES["en"])


def test_arabic_is_the_default(client):
    page = text(client.get("/login"))
    assert 'lang="ar" dir="rtl"' in page
    assert "bootstrap.rtl.min.css" in page
    assert labels.t("LOGIN_TITLE", "ar") in page


def test_switch_to_english(client):
    client.get("/language/en")
    page = text(client.get("/login"))
    assert 'lang="en" dir="ltr"' in page
    assert "bootstrap.min.css" in page and "bootstrap.rtl.min.css" not in page
    assert labels.t("LOGIN_TITLE", "en") in page
    assert labels.t("SWITCH_LANGUAGE", "en") in page   # link back to Arabic


def test_switch_back_to_arabic(client):
    client.get("/language/en")
    client.get("/language/ar")
    assert 'dir="rtl"' in text(client.get("/login"))


def test_unknown_language_is_ignored(client):
    client.get("/language/fr")
    assert 'lang="ar"' in text(client.get("/login"))


def test_switch_returns_to_same_page(client):
    response = client.get("/language/en", headers={"Referer": "http://localhost/register"})
    assert response.headers["Location"].endswith("/register")


def test_switch_never_redirects_to_another_site(client):
    response = client.get("/language/en", headers={"Referer": "https://evil.example.com/"})
    assert "evil.example.com" not in response.headers["Location"]


def test_messages_follow_the_language(client):
    client.get("/language/en")
    page = text(register(client, password="weak"))
    assert labels.t("PASSWORD_WEAK", "en") in page


def test_language_survives_login_and_logout(client):
    client.get("/language/en")
    register(client)
    assert 'lang="en"' in text(login(client))
    assert 'lang="en"' in text(client.get("/logout", follow_redirects=True))


def test_business_types_follow_the_language(client):
    client.get("/language/en")
    register(client)
    login(client)
    page = text(client.get("/business"))
    assert labels.BUSINESS_TYPES["en"]["home"] in page
    assert labels.BUSINESS_TYPES["ar"]["home"] not in page


@pytest.mark.parametrize("language", ["ar", "en"])
def test_default_categories_shown_in_chosen_language(client, language):
    register(client)
    login(client)
    client.post("/business", data={"name": "Shop", "type": "retail"})

    connection = sqlite3.connect(db.DB_PATH)
    connection.row_factory = sqlite3.Row
    rows = connection.execute("SELECT * FROM categories ORDER BY category_id").fetchall()
    connection.close()

    assert len(rows) == 9 and all(row["category_key"] for row in rows)
    shown = [labels.category_name(row, language) for row in rows]
    assert shown == [labels.CATEGORY_NAMES[language][key] for key, _ in labels.DEFAULT_CATEGORIES]


def test_user_made_category_keeps_its_name_in_both_languages():
    row = {"category_key": None, "category_name": "حلويات"}
    assert labels.category_name(row, "ar") == "حلويات"
    assert labels.category_name(row, "en") == "حلويات"


def test_error_page_in_english(client):
    client.get("/language/en")
    page = text(client.get("/no-such-page"))
    assert labels.t("PAGE_NOT_FOUND", "en") in page and 'dir="ltr"' in page
