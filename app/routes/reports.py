"""Reports: monthly and yearly, on screen and as a CSV download.
Every number comes from the same functions the dashboard uses."""
import csv
import io
from datetime import date

from flask import (Blueprint, Response, redirect, render_template, request,
                   session, url_for)

from app import analytics, labels
from app.db import get_db_connection
from app.routes.auth import login_required
from app.money import format_jod
from app.routes.budgets import budget_total, budget_vs_actual
from app.routes.business import get_business
from app.routes.dashboard import add_months, make_forecast, monthly_totals, months_between
from app.routes.transactions import valid_month

bp = Blueprint("reports", __name__)

REPORT_MONTHS = 12


def totals_by_category(connection, business_id, months, kind):
    """[{name, total, share}] for the given months and one type, biggest first.
    share = percent of the period's total for that type (None if the total is 0)."""
    rows = connection.execute(
        "SELECT c.category_name, c.category_key, SUM(t.amount_fils) AS total "
        "FROM transactions t JOIN categories c ON c.category_id = t.category_id "
        "WHERE t.business_id = ? AND t.txn_type = ? "
        "AND substr(t.txn_date, 1, 7) BETWEEN ? AND ? "
        "GROUP BY c.category_id ORDER BY total DESC",
        (business_id, kind, months[0], months[-1]),
    ).fetchall()
    grand_total = sum(r["total"] for r in rows)
    return [{
        "name": labels.category_name(r),
        "total": r["total"],
        "share": r["total"] * 100 / grand_total if grand_total else None,
    } for r in rows], grand_total


def summary(connection, business_id, months, forecast_month):
    """Everything a report shows for `months` (a month or a whole year)."""
    expenses, expense = totals_by_category(connection, business_id, months, "expense")
    incomes, income = totals_by_category(connection, business_id, months, "income")
    compared = budget_vs_actual(connection, business_id, months)
    return {
        "expenses": expenses, "expense_total": expense,
        "incomes": incomes, "income_total": income,
        "net": income - expense,
        "budgets": compared,
        "budget_total": budget_total(compared),
        "margin": analytics.net_profit_margin(income, expense),
        "expense_ratio": analytics.expense_ratio(income, expense),
        "adherence": analytics.adherence_rate(
            [(c["spent"], c["planned"]) for c in compared
             if c["row"]["category_id"] is not None]),
        "forecast_month": forecast_month,
        "forecast": {kind: make_forecast(connection, business_id, kind, forecast_month)
                     for kind in ("income", "expense")},
    }


def month_table(connection, business_id, months):
    """[{month, income, expense, net}] in the order of `months`."""
    incomes = monthly_totals(connection, business_id, "income", months)
    expenses = monthly_totals(connection, business_id, "expense", months)
    return [{"month": m, "income": i, "expense": e, "net": i - e}
            for m, i, e in zip(months, incomes, expenses)]


def valid_year(text):
    """'2026' -> '2026'; anything else -> this year."""
    if text and len(text) == 4 and text.isascii() and text.isdigit() and "1900" <= text <= "2999":
        return text
    return str(date.today().year)


def load_month(connection, business_id, month):
    data = summary(connection, business_id, [month], month)
    # Income vs expenses for the 12 months ending at the chosen month.
    months = months_between(add_months(month, -(REPORT_MONTHS - 1)), month)
    data["rows"] = month_table(connection, business_id, months)
    return data


def load_year(connection, business_id, year):
    months = months_between(f"{year}-01", f"{year}-12")  # this year only
    last = connection.execute(
        "SELECT MAX(substr(txn_date, 1, 7)) FROM transactions "
        "WHERE business_id = ? AND substr(txn_date, 1, 4) = ?",
        (business_id, year),
    ).fetchone()[0]
    # Forecast the month after the last month of this year that has data.
    forecast_month = add_months(last or f"{year}-12", 1)
    data = summary(connection, business_id, months, forecast_month)
    data["rows"] = month_table(connection, business_id, months)
    return data


def safe_cell(text):
    """Stop spreadsheet programs from running a name like "=1+1" as a formula."""
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def percent_text(value):
    return labels.t("NOT_AVAILABLE") if value is None else f"{value:.1f}%"


def csv_response(data, title, period, filename):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow([title, period])

    w.writerow([])
    w.writerow([labels.t("PERFORMANCE")])
    w.writerow([labels.t("TOTAL_INCOME"), format_jod(data["income_total"])])
    w.writerow([labels.t("TOTAL_EXPENSE"), format_jod(data["expense_total"])])
    w.writerow([labels.t("NET"), format_jod(data["net"])])
    w.writerow([labels.t("KPI_MARGIN"), percent_text(data["margin"])])
    w.writerow([labels.t("KPI_EXPENSE_RATIO"), percent_text(data["expense_ratio"])])
    w.writerow([labels.t("KPI_ADHERENCE"), percent_text(data["adherence"])])

    for key, rows in (("TYPE_INCOME", data["incomes"]), ("TYPE_EXPENSE", data["expenses"])):
        w.writerow([])
        w.writerow([labels.t(key), labels.t("AMOUNT_JOD"), labels.t("SHARE")])
        for r in rows:
            w.writerow([safe_cell(r["name"]), format_jod(r["total"]), percent_text(r["share"])])

    w.writerow([])
    w.writerow([labels.t("BUDGET_VS_ACTUAL")])
    w.writerow([labels.t("BUDGET_ITEM"), labels.t("PLANNED"), labels.t("SPENT"),
                labels.t("VARIANCE"), labels.t("VARIANCE_PCT")])
    lines = [(safe_cell(labels.budget_name(b["row"])), b) for b in data["budgets"]]
    if data["budget_total"]:
        lines.append((labels.t("TOTAL"), data["budget_total"]))
    for name, b in lines:
        w.writerow([name, format_jod(b["planned"]), format_jod(b["spent"]),
                    format_jod(b["variance"]), percent_text(b["variance_pct"])])

    w.writerow([])
    w.writerow([labels.t("FORECAST_FOR", month=data["forecast_month"])])
    for kind, key in (("income", "FORECAST_INCOME"), ("expense", "FORECAST_EXPENSE")):
        f = data["forecast"][kind]
        if f is None:
            w.writerow([labels.t(key), labels.t("FORECAST_NOT_ENOUGH")])
        else:
            low, high = (None if v is None else round(v) for v in (f["lower"], f["upper"]))
            w.writerow([labels.t(key), format_jod(round(f["predicted"])),
                        format_jod(low), format_jod(high),
                        labels.t("METHOD_" + f["method"].upper())])
    income_f, expense_f = data["forecast"]["income"], data["forecast"]["expense"]
    if income_f and expense_f:
        w.writerow([labels.t("NET"),
                    format_jod(round(income_f["predicted"]) - round(expense_f["predicted"]))])

    w.writerow([])
    w.writerow([labels.t("MONTH"), labels.t("TOTAL_INCOME"), labels.t("TOTAL_EXPENSE"),
                labels.t("NET")])
    for r in data["rows"]:
        w.writerow([r["month"], format_jod(r["income"]), format_jod(r["expense"]),
                    format_jod(r["net"])])

    # The BOM at the start makes Excel read the Arabic text correctly.
    return Response("\ufeff" + out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={filename}"})


@bp.route("/reports")
@login_required
def report():
    business = get_business(session["user_id"])
    if business is None:
        return redirect(url_for("index"))
    month = valid_month(request.args.get("month"))

    connection = get_db_connection()
    try:
        data = load_month(connection, business["business_id"], month)
    finally:
        connection.close()

    if request.args.get("format") == "csv":
        return csv_response(data, labels.t("REPORT_MONTHLY"), month,
                            f"bizbudget-{month}.csv")
    data["rows"].reverse()  # newest month first on screen
    return render_template("reports.html", month=month, data=data)


@bp.route("/reports/yearly")
@login_required
def yearly_report():
    business = get_business(session["user_id"])
    if business is None:
        return redirect(url_for("index"))
    year = valid_year(request.args.get("year"))

    connection = get_db_connection()
    try:
        data = load_year(connection, business["business_id"], year)
    finally:
        connection.close()

    if request.args.get("format") == "csv":
        return csv_response(data, labels.t("REPORT_YEARLY"), year, f"bizbudget-{year}.csv")
    return render_template("report_yearly.html", year=year, data=data)
