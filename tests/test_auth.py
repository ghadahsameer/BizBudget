"""Tests for register, login, logout, login_required and business setup."""
import sqlite3

import pytest

import app.db as db
from app import labels
from app.routes.auth import is_strong_password, is_valid_email
from tests.conftest import STRONG_PASSWORD, login, register, text


# ---- the checking functions ----

@pytest.mark.parametrize("email", ["lujain@gmail.com", "a.b@uni.edu.jo"])
def test_valid_emails(email):
    assert is_valid_email(email)


@pytest.mark.parametrize("email", ["lujain", "lujain@gmail", "a b@x.com", "@x.com", "a@@x.com", ""])
def test_invalid_emails(email):
    assert not is_valid_email(email)


@pytest.mark.parametrize("password", ["Strong@123", "Ab1!abcd"])
def test_strong_passwords(password):
    assert is_strong_password(password)


@pytest.mark.parametrize("password", [
    "Sh0rt!",       # too short
    "alllower1!",   # no capital
    "ALLUPPER1!",   # no small letter
    "NoDigits!!",   # no number
    "NoSpecial12",  # no special character
])
def test_weak_passwords(password):
    assert not is_strong_password(password)


# ---- register ----

def test_register_success(client):
    assert labels.t("REGISTER_SUCCESS") in text(register(client))


def test_register_missing_fields(client):
    response = client.post("/register", data={"name": "", "email": "", "password": ""})
    assert labels.t("REGISTER_MISSING_FIELDS") in text(response)


def test_register_bad_email(client):
    assert labels.t("EMAIL_INVALID") in text(register(client, email="lujain@gmail"))


def test_register_weak_password(client):
    assert labels.t("PASSWORD_WEAK") in text(register(client, password="password1"))


def test_register_duplicate_email_any_case(client):
    register(client, email="user@example.com")
    assert labels.t("EMAIL_TAKEN") in text(register(client, email="USER@example.com"))


def test_password_is_stored_hashed(client):
    register(client)
    connection = sqlite3.connect(db.DB_PATH)
    stored = connection.execute("SELECT password_hash FROM users").fetchone()[0]
    connection.close()
    assert stored != STRONG_PASSWORD


# ---- login / logout / login_required ----

def test_login_wrong_password(client):
    register(client)
    assert labels.t("LOGIN_FAILED") in text(login(client, password="Wrong@123"))


def test_login_unknown_email_same_message(client):
    assert labels.t("LOGIN_FAILED") in text(login(client, email="nobody@example.com"))


def test_login_success_shows_name(client):
    register(client, name="Lujain")
    page = text(login(client))
    assert labels.t("LOGIN_SUCCESS") in page and "Lujain" in page


def test_logout(client):
    register(client)
    login(client)
    assert labels.t("LOGOUT_SUCCESS") in text(client.get("/logout", follow_redirects=True))


def test_business_page_needs_login(client):
    response = client.get("/business", follow_redirects=True)
    assert labels.t("LOGIN_REQUIRED") in text(response)


# ---- business setup ----

def test_new_user_is_sent_to_business_setup(client):
    register(client)
    assert labels.t("BUSINESS_SETUP_FIRST") in text(login(client))


def test_business_setup_creates_9_default_categories(client):
    register(client)
    login(client)
    page = text(client.post("/business", data={"name": "مخبز", "type": "home"}, follow_redirects=True))
    assert labels.t("BUSINESS_SAVED") in page

    connection = sqlite3.connect(db.DB_PATH)
    rows = connection.execute("SELECT category_type FROM categories").fetchall()
    connection.close()
    assert len(rows) == 9
    assert sum(1 for (kind,) in rows if kind == "income") == 3


def test_business_edit_does_not_duplicate(client):
    register(client)
    login(client)
    client.post("/business", data={"name": "Old", "type": "home"})
    client.post("/business", data={"name": "New", "type": "food"})

    connection = sqlite3.connect(db.DB_PATH)
    businesses = connection.execute("SELECT business_name, business_type FROM businesses").fetchall()
    categories = connection.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
    connection.close()
    assert businesses == [("New", "food")]
    assert categories == 9


@pytest.mark.parametrize("form", [{"name": "", "type": "home"}, {"name": "X", "type": "hacked"}])
def test_business_rejects_bad_input(client, form):
    register(client)
    login(client)
    assert labels.t("BUSINESS_NAME_REQUIRED") in text(client.post("/business", data=form))


# ---- Arabic pages ----

@pytest.mark.parametrize("url", ["/", "/login", "/register", "/page-that-does-not-exist"])
def test_pages_are_arabic_rtl(client, url):
    page = text(client.get(url))
    assert 'lang="ar" dir="rtl"' in page
    assert "bootstrap.rtl.min.css" in page
