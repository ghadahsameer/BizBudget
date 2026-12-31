"""Dashboard: the month at a glance, budgets, latest alerts, charts, forecast (Phase 4-5)."""
from flask import Blueprint, redirect, render_template, request, session, url_for

from app import analytics, labels
from app.db import get_db_connection
from app.routes.auth import login_required
from app.routes.budgets import budget_total, budget_vs_actual, budgets_with_spending
from app.routes.business import get_business
from app.routes.transactions import valid_month

bp = Blueprint("dashboard", __name__)

CHART_MONTHS = 6  # income vs expenses chart: the chosen month and 5 before it


def add_months(month, n):
    """'2026-01' + (-2) -> '2025-11'."""
    year, mon = map(int, month.split("-"))
    total = year * 12 + (mon - 1) + n
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def months_between(first, last):
    """['2026-01', '2026-02', ...] from first to last (inclusive)."""
    months = []
    while first <= last:
        months.append(first)
        first = add_months(first, 1)
    return months


def monthly_totals(connection, business_id, kind, months):
    """Total income or expense (fils) for each month in `months`; 0 if none."""
    rows = connection.execute(
        "SELECT substr(txn_date, 1, 7) AS month, SUM(amount_fils) AS total "
        "FROM transactions WHERE business_id = ? AND txn_type = ? GROUP BY month",
        (business_id, kind),
    ).fetchall()
    totals = {r["month"]: r["total"] for r in rows}
    return [totals.get(m, 0) for m in months]


def make_forecast(connection, business_id, kind, month):
    """Forecast `kind` for `month` from all full months before it, save it in
    the forecasts table (replacing an older one) and return it (or None)."""
    first = connection.execute(
        "SELECT MIN(substr(txn_date, 1, 7)) FROM transactions WHERE business_id = ?",
        (business_id,),
    ).fetchone()[0]
    history = []
    if first and first < month:
        history = monthly_totals(connection, business_id, kind,
                                 months_between(first, add_months(month, -1)))
    result = analytics.forecast(history)
    connection.execute(
        "DELETE FROM forecasts WHERE business_id = ? AND target_month = ? AND kind = ?",
        (business_id, month, kind),
    )
    if result is not None:
        connection.execute(
            "INSERT INTO forecasts (business_id, target_month, kind, method, predicted_fils, "
            "lower_fils, upper_fils) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (business_id, month, kind, result["method"], round(result["predicted"]),
             None if result["lower"] is None else round(result["lower"]),
             None if result["upper"] is None else round(result["upper"])),
        )
    connection.commit()
    if result is not None:
        result["months"] = len(history)
    return result


@bp.route("/dashboard")
@login_required
def dashboard():
    business = get_business(session["user_id"])
    if business is None:
        return redirect(url_for("index"))
    business_id = business["business_id"]
    month = valid_month(request.args.get("month"))

    connection = get_db_connection()
    try:
        # 1. This month's totals
        income, expense = (monthly_totals(connection, business_id, kind, [month])[0]
                           for kind in ("income", "expense"))

        # 2. Budgets with progress
        budgets = [{
            "row": r,
            "percent": analytics.percent_used(r["spent_fils"], r["planned_amount_fils"]),
            "level": analytics.alert_level(r["spent_fils"], r["planned_amount_fils"],
                                           r["warning_pct"], r["critical_pct"]),
        } for r in budgets_with_spending(connection, business_id, month)]

        # KPIs (proposal section 9.1); None means "not available"
        compared = budget_vs_actual(connection, business_id, [month])
        kpis = {
            "margin": analytics.net_profit_margin(income, expense),
            "expense_ratio": analytics.expense_ratio(income, expense),
            "adherence": analytics.adherence_rate(
                [(c["spent"], c["planned"]) for c in compared
                 if c["row"]["category_id"] is not None]),
            "total": budget_total(compared),
        }

        # 3. Latest 5 unread alerts (text in the user's language)
        alerts = [labels.alert_text(r, r["notif_type"]) for r in connection.execute(
            "SELECT n.notif_type, b.*, c.category_name, c.category_key "
            "FROM notifications n JOIN budgets b ON b.budget_id = n.budget_id "
            "LEFT JOIN categories c ON c.category_id = b.category_id "
            "WHERE n.business_id = ? AND n.is_read = 0 "
            "ORDER BY n.notification_id DESC LIMIT 5",
            (business_id,),
        )]

        # 4. Chart: income vs expenses for the last 6 months
        chart_months = months_between(add_months(month, -(CHART_MONTHS - 1)), month)
        trend = {
            "labels": chart_months,
            "income": [f / 1000 for f in monthly_totals(connection, business_id, "income", chart_months)],
            "expense": [f / 1000 for f in monthly_totals(connection, business_id, "expense", chart_months)],
        }

        # 5. Chart: this month's expenses by category
        by_category = connection.execute(
            "SELECT c.category_name, c.category_key, SUM(t.amount_fils) AS total "
            "FROM transactions t JOIN categories c ON c.category_id = t.category_id "
            "WHERE t.business_id = ? AND t.txn_type = 'expense' AND substr(t.txn_date, 1, 7) = ? "
            "GROUP BY c.category_id ORDER BY total DESC",
            (business_id, month),
        ).fetchall()
        categories = {
            "labels": [labels.category_name(r) for r in by_category],
            "values": [r["total"] / 1000 for r in by_category],
        }

        # 6. Forecast for this month (saved in the forecasts table)
        forecasts = {kind: make_forecast(connection, business_id, kind, month)
                     for kind in ("income", "expense")}
    finally:
        connection.close()

    return render_template("dashboard.html", business=business, month=month,
                           income=income, expense=expense, profit=income - expense,
                           budgets=budgets, alerts=alerts, trend=trend,
                           categories=categories, forecasts=forecasts, kpis=kpis)
