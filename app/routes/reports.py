"""Reports page: totals by category for a month, and income vs expenses
for 12 months (Phase 4, Mira)."""
from flask import Blueprint, redirect, render_template, request, session, url_for

from app import labels
from app.db import get_db_connection
from app.routes.auth import login_required
from app.routes.business import get_business
from app.routes.dashboard import add_months, monthly_totals, months_between
from app.routes.transactions import valid_month

bp = Blueprint("reports", __name__)

REPORT_MONTHS = 12


def totals_by_category(connection, business_id, month, kind):
    """[{name, total, share}] for one month and one type, biggest first.
    share = percent of the month's total for that type (None if the total is 0)."""
    rows = connection.execute(
        "SELECT c.category_name, c.category_key, SUM(t.amount_fils) AS total "
        "FROM transactions t JOIN categories c ON c.category_id = t.category_id "
        "WHERE t.business_id = ? AND t.txn_type = ? AND substr(t.txn_date, 1, 7) = ? "
        "GROUP BY c.category_id ORDER BY total DESC",
        (business_id, kind, month),
    ).fetchall()
    grand_total = sum(r["total"] for r in rows)
    return [{
        "name": labels.category_name(r),
        "total": r["total"],
        "share": r["total"] * 100 / grand_total if grand_total else None,
    } for r in rows], grand_total


@bp.route("/reports")
@login_required
def report():
    business = get_business(session["user_id"])
    if business is None:
        return redirect(url_for("index"))
    business_id = business["business_id"]
    month = valid_month(request.args.get("month"))

    connection = get_db_connection()
    try:
        # 1. Totals by category for the chosen month
        expenses, expense_total = totals_by_category(connection, business_id, month, "expense")
        incomes, income_total = totals_by_category(connection, business_id, month, "income")

        # 2. Income vs expenses for the 12 months ending at the chosen month
        months = months_between(add_months(month, -(REPORT_MONTHS - 1)), month)
        income_by_month = monthly_totals(connection, business_id, "income", months)
        expense_by_month = monthly_totals(connection, business_id, "expense", months)
    finally:
        connection.close()

    year_rows = [{"month": m, "income": i, "expense": e, "net": i - e}
                 for m, i, e in zip(months, income_by_month, expense_by_month)]
    year_rows.reverse()  # newest month first
    return render_template(
        "reports.html", month=month,
        expenses=expenses, expense_total=expense_total,
        incomes=incomes, income_total=income_total,
        year_rows=year_rows,
        year_income=sum(income_by_month), year_expense=sum(expense_by_month),
    )
