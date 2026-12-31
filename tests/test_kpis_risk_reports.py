"""Tests for the KPIs, the forecast-risk alert and the report downloads."""
from datetime import date

from app import analytics, labels
from app.routes.dashboard import add_months
from tests.conftest import login, register, text
from tests.test_dashboard import add, query, setup_user

THIS_MONTH = date.today().strftime("%Y-%m")


def history(client, amount="500"):
    """The same expense in each of the 3 months before this one."""
    for back in (3, 2, 1):
        add(client, "expense", "rent", amount, f"{add_months(THIS_MONTH, -back)}-10")


def budget(client, amount, month=THIS_MONTH, category=""):
    client.post("/budgets/new", data={"category_id": category, "budget_month": month,
                                      "amount": amount})


def risk_alerts():
    return query("SELECT * FROM notifications WHERE notif_type = 'forecast_risk'")


def test_kpi_formulas():
    assert analytics.net_profit_margin(2_000, 500) == 75
    assert analytics.expense_ratio(2_000, 500) == 25
    assert analytics.variance(1_200, 1_000) == (200, 20)
    assert analytics.adherence_rate([(50, 100), (100, 100), (101, 100), (0, 10)]) == 75
    assert analytics.net_profit_margin(0, 500) is None
    assert analytics.expense_ratio(0, 500) is None
    assert analytics.adherence_rate([]) is None


def test_dashboard_shows_kpis(client):
    setup_user(client)
    add(client, "income", "sales", "1000", "2026-10-01")
    add(client, "expense", "rent", "250", "2026-10-02")
    budget(client, "200", "2026-10")
    page = text(client.get("/dashboard?month=2026-10"))
    assert labels.t("KPI_MARGIN") in page and "75.0%" in page and "25.0%" in page
    assert "50.000" in page   # variance: 250 spent - 200 planned


def test_forecast_risk_alert_saved_once(client):
    setup_user(client)
    history(client)
    budget(client, "400")
    assert len(risk_alerts()) == 1
    add(client, "expense", "rent", "1", f"{THIS_MONTH}-01")
    assert len(risk_alerts()) == 1
    assert THIS_MONTH in text(client.get("/notifications"))


def test_no_risk_when_forecast_is_within_budget(client):
    setup_user(client)
    history(client)
    budget(client, "500")     # equal is not "above"
    assert risk_alerts() == []


def test_no_risk_with_short_history_or_no_budget(client):
    setup_user(client)
    add(client, "expense", "rent", "900", f"{add_months(THIS_MONTH, -1)}-10")
    budget(client, "100")
    assert risk_alerts() == []


def test_risk_alert_removed_when_no_longer_true(client):
    setup_user(client)
    history(client)
    budget(client, "400")
    budget_id = query("SELECT budget_id FROM budgets")[0][0]
    client.post(f"/budgets/{budget_id}/edit",
                data={"category_id": "", "budget_month": THIS_MONTH, "amount": "900"})
    assert risk_alerts() == []


def test_yearly_report_only_that_year(client):
    setup_user(client)
    add(client, "expense", "rent", "111", "2025-12-31")
    add(client, "expense", "rent", "222", "2026-06-15")
    add(client, "expense", "rent", "333", "2027-01-01")
    csv = text(client.get("/reports/yearly?year=2026&format=csv"))
    assert "222.000" in csv
    assert "111.000" not in csv.split(labels.t("FORECAST_FOR", month="2026-07"))[0]
    assert "333.000" not in csv
    assert labels.t("REPORT_YEARLY") in text(client.get("/reports/yearly?year=2026"))


def test_monthly_csv_download(client):
    setup_user(client)
    add(client, "income", "sales", "1000", "2026-10-01")
    add(client, "expense", "rent", "250", "2026-10-02")
    budget(client, "200", "2026-10")
    response = client.get("/reports?month=2026-10&format=csv")
    assert response.mimetype == "text/csv"
    assert "attachment" in response.headers["Content-Disposition"]
    body = text(response)
    assert body.startswith("\ufeff") and "750.000" in body and "25.0%" in body


def test_csv_cannot_start_a_formula(client):
    setup_user(client)
    client.post("/categories", data={"name": "=1+1", "category_type": "expense"})
    row = query("SELECT category_id FROM categories WHERE category_name = '=1+1'")
    assert row, "category form field names changed"
    client.post("/transactions/new", data={"txn_type": "expense", "category_id": row[0][0],
                "amount": "5", "txn_date": "2026-10-01", "description": ""})
    assert "'=1+1" in text(client.get("/reports?month=2026-10&format=csv"))


def test_downloads_need_login(client):
    for url in ("/reports?format=csv", "/reports/yearly?format=csv"):
        assert client.get(url).status_code == 302


def test_one_business_never_sees_another(client):
    setup_user(client)
    add(client, "expense", "rent", "777", "2026-10-01")
    client.get("/logout")
    register(client, email="other@example.com")
    login(client, email="other@example.com")
    client.post("/business", data={"name": "Other", "type": "home"})
    assert "777.000" not in text(client.get("/reports/yearly?year=2026&format=csv"))


def test_report_pages_render_in_both_languages(client):
    setup_user(client)
    history(client)
    add(client, "income", "sales", "1000", f"{THIS_MONTH}-01")
    budget(client, "400")
    budget(client, "100", category=query(
        "SELECT category_id FROM categories WHERE category_key = 'rent'")[0][0])
    for language in ("ar", "en"):
        client.get(f"/language/{language}")
        for url in ("/reports", "/reports/yearly", "/reports/yearly?year=abc",
                    "/reports/yearly?year=1900", "/dashboard", "/notifications"):
            response = client.get(url)
            assert response.status_code == 200, url
        assert labels.t("BUDGET_VS_ACTUAL", language) in text(client.get("/reports"))
