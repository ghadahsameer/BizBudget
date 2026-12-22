"""Tests for the dashboard page (Phase 5) and saving forecasts (Phase 4)."""
import sqlite3

import app.db as db
from app import labels
from tests.conftest import login, register, text


def setup_user(client):
    register(client)
    login(client)
    client.post("/business", data={"name": "Lujain Sweets", "type": "home"})


def query(sql, args=()):
    connection = sqlite3.connect(db.DB_PATH)
    connection.row_factory = sqlite3.Row
    rows = connection.execute(sql, args).fetchall()
    connection.close()
    return rows


def category_id(key):
    return query("SELECT category_id FROM categories WHERE category_key = ?", (key,))[0][0]


def add(client, kind, key, amount, date):
    client.post("/transactions/new", data={"txn_type": kind, "category_id": category_id(key),
                                           "amount": amount, "txn_date": date, "description": ""})


def test_needs_login(client):
    assert labels.t("LOGIN_REQUIRED") in text(client.get("/dashboard", follow_redirects=True))


def test_home_page_goes_to_dashboard_after_login(client):
    setup_user(client)
    response = client.get("/")
    assert response.status_code == 302 and response.headers["Location"].endswith("/dashboard")


def test_visitor_still_sees_welcome_page(client):
    assert labels.t("HELLO") in text(client.get("/"))


def test_month_totals_and_profit(client):
    setup_user(client)
    add(client, "income", "sales", "1000", "2026-12-03")
    add(client, "expense", "rent", "300.250", "2026-12-04")
    page = text(client.get("/dashboard?month=2026-12"))
    assert "Lujain Sweets" in page
    assert "1,000.000" in page and "300.250" in page and "699.750" in page


def test_forecast_needs_3_months(client):
    setup_user(client)
    add(client, "expense", "rent", "100", "2026-11-01")
    page = text(client.get("/dashboard?month=2026-12"))
    assert labels.t("FORECAST_NOT_ENOUGH") in page
    assert query("SELECT * FROM forecasts") == []


def test_forecast_plan_values_shown_and_saved(client):
    setup_user(client)
    for month, amount in [("09", "1800"), ("10", "1850"), ("11", "1920.5")]:
        add(client, "expense", "rent", amount, f"2026-{month}-15")
    page = text(client.get("/dashboard?month=2026-12"))
    assert "1,856.833" in page
    assert labels.t("METHOD_MOVING_AVERAGE") in page
    saved = query("SELECT * FROM forecasts WHERE kind = 'expense'")
    assert len(saved) == 1
    assert (saved[0]["target_month"], saved[0]["method"], saved[0]["predicted_fils"]) == \
        ("2026-12", "moving_average", 1_856_833)


def test_forecast_not_duplicated_on_reload(client):
    setup_user(client)
    for month in ("09", "10", "11"):
        add(client, "expense", "rent", "100", f"2026-{month}-15")
    client.get("/dashboard?month=2026-12")
    client.get("/dashboard?month=2026-12")
    assert len(query("SELECT * FROM forecasts WHERE kind = 'expense'")) == 1


def test_missing_month_counts_as_zero(client):
    setup_user(client)
    add(client, "expense", "rent", "300", "2026-08-15")   # September has nothing
    add(client, "expense", "rent", "300", "2026-10-15")
    add(client, "expense", "rent", "300", "2026-11-15")
    client.get("/dashboard?month=2026-12")
    # 4 months (Aug, Sep=0, Oct, Nov) -> average of last 3 = 200
    assert query("SELECT predicted_fils FROM forecasts WHERE kind = 'expense'")[0][0] == 200_000


def test_budgets_and_latest_alerts_shown(client):
    setup_user(client)
    client.post("/budgets/new", data={"category_id": "", "budget_month": "2026-12", "amount": "100"})
    add(client, "expense", "rent", "95", "2026-12-10")
    page = text(client.get("/dashboard?month=2026-12"))
    assert labels.t("BUDGET_OVERALL") in page and "95%" in page
    assert "90" in page and labels.t("NO_ALERTS") not in page


def test_category_chart_data_uses_language(client):
    setup_user(client)
    add(client, "expense", "rent", "50", "2026-12-10")
    client.get("/language/en")
    page = text(client.get("/dashboard?month=2026-12"))
    assert '"Rent"' in page                      # chart label in English
    assert labels.t("DASHBOARD_TITLE", "en") in page


def test_empty_month(client):
    setup_user(client)
    page = text(client.get("/dashboard?month=2026-12"))
    assert labels.t("NO_DATA") in page and labels.t("NO_ALERTS") in page


def test_range_shown_only_when_it_has_a_width(client):
    setup_user(client)
    for month, amount in [("07", "100"), ("08", "100"), ("09", "100"), ("10", "200"), ("11", "100")]:
        add(client, "expense", "rent", amount, f"2026-{month}-15")
    page = text(client.get("/dashboard?month=2026-12"))
    saved = query("SELECT * FROM forecasts WHERE kind = 'expense'")[0]
    assert saved["lower_fils"] < saved["upper_fils"]
    assert labels.t("FORECAST_RANGE").split("{")[0] in page


def test_flat_data_hides_range(client):
    setup_user(client)
    for month in ("07", "08", "09", "10", "11"):
        add(client, "expense", "rent", "100", f"2026-{month}-15")
    page = text(client.get("/dashboard?month=2026-12"))
    assert labels.t("FORECAST_RANGE").split("{")[0] not in page
