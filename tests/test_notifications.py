"""Tests for the notifications page (Phase 3, Mira)."""
import sqlite3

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


def make_alerts(client):
    """Overall budget 100 JOD, then spend 80 (75% alert) and 25 more (100% alert)."""
    client.post("/budgets/new", data={"category_id": "", "budget_month": MONTH, "amount": "100"})
    rent = query("SELECT category_id FROM categories WHERE category_key = 'rent' "
                 "ORDER BY category_id DESC")[0][0]
    for amount in ("80", "25"):
        client.post("/transactions/new", data={"txn_type": "expense", "category_id": rent,
                    "amount": amount, "txn_date": f"{MONTH}-10", "description": ""})


def unread():
    return query("SELECT COUNT(*) FROM notifications WHERE is_read = 0")[0][0]


def test_needs_login(client):
    assert labels.t("LOGIN_REQUIRED") in text(client.get("/notifications", follow_redirects=True))


def test_empty(client):
    setup_user(client)
    assert labels.t("NOTIFICATIONS_NONE") in text(client.get("/notifications"))


def test_lists_alerts_newest_first(client):
    setup_user(client)
    make_alerts(client)
    page = text(client.get("/notifications"))
    exceeded = labels.t("ALERT_EXCEEDED", name=labels.t("BUDGET_OVERALL"), month=MONTH)
    warning = labels.t("ALERT_REACHED", name=labels.t("BUDGET_OVERALL"), month=MONTH, pct=75)
    assert exceeded in page and warning in page
    alerts_list = page.split('<div class="list-group">')[1]   # skip flash messages
    assert alerts_list.index(exceeded) < alerts_list.index(warning)


def test_text_follows_language(client):
    setup_user(client)
    make_alerts(client)
    client.get("/language/en")
    page = text(client.get("/notifications"))
    assert "is over budget" in page and labels.t("MARK_ALL_READ", "en") in page


def test_navbar_badge_shows_unread_count(client):
    setup_user(client)
    make_alerts(client)
    page = text(client.get("/transactions"))
    assert 'text-bg-warning">2</span>' in page


def test_mark_one_as_read(client):
    setup_user(client)
    make_alerts(client)
    first = query("SELECT notification_id FROM notifications ORDER BY notification_id")[0][0]
    client.post(f"/notifications/{first}/read")
    assert unread() == 1
    assert labels.t("READ") in text(client.get("/notifications"))


def test_mark_all_as_read(client):
    setup_user(client)
    make_alerts(client)
    page = text(client.post("/notifications/read-all", follow_redirects=True))
    assert labels.t("NOTIFICATIONS_ALL_READ") in page
    assert unread() == 0
    assert "text-bg-warning" not in page.split("<main")[0]   # badge gone


def test_read_alerts_leave_the_dashboard(client):
    setup_user(client)
    make_alerts(client)
    client.post("/notifications/read-all")
    assert labels.t("NO_ALERTS") in text(client.get(f"/dashboard?month={MONTH}"))


def test_mark_read_needs_post(client):
    setup_user(client)
    make_alerts(client)
    assert client.get("/notifications/read-all").status_code == 405
    assert unread() == 2


def test_other_user_cannot_see_or_mark(client):
    setup_user(client, "owner@example.com")
    make_alerts(client)
    first = query("SELECT notification_id FROM notifications")[0][0]
    client.get("/logout")
    setup_user(client, "other@example.com")
    assert labels.t("NOTIFICATIONS_NONE") in text(client.get("/notifications"))
    client.post(f"/notifications/{first}/read")
    client.post("/notifications/read-all")
    assert unread() == 2
