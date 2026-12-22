"""Shared test setup: every test gets a fresh app with its own temporary
database, so tests never touch your real bizbudget.db."""
import pytest

import app.db as db
from app import create_app

STRONG_PASSWORD = "Strong@123"


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Point the database at a temporary file for this one test.
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def register(client, email="user@example.com", password=STRONG_PASSWORD, name="Test User"):
    return client.post("/register", data={"name": name, "email": email, "password": password},
                       follow_redirects=True)


def login(client, email="user@example.com", password=STRONG_PASSWORD):
    return client.post("/login", data={"email": email, "password": password},
                       follow_redirects=True)


def text(response):
    return response.get_data(as_text=True)
