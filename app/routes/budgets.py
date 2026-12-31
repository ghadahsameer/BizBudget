"""Budgets (overall or per category, per month) and budget alerts (Phase 3)."""
import sqlite3
from datetime import date

from flask import (Blueprint, abort, flash, redirect, render_template, request,
                   session, url_for)

from app import analytics, labels
from app.db import get_db_connection
from app.money import to_fils
from app.routes.auth import login_required
from app.routes.business import get_business
from app.routes.transactions import valid_month

bp = Blueprint("budgets", __name__)


def current_business_id():
    business = get_business(session["user_id"])
    return business["business_id"] if business else None


def budgets_with_spending(connection, business_id, month):
    """The month's budgets, each with `spent_fils` = expenses counted against it.

    Overall budget (category_id NULL): all expenses of the month.
    Category budget: only expenses in that category.
    """
    return connection.execute(
        """
        SELECT b.*, c.category_name, c.category_key,
               (SELECT COALESCE(SUM(t.amount_fils), 0) FROM transactions t
                 WHERE t.business_id = b.business_id
                   AND t.txn_type = 'expense'
                   AND substr(t.txn_date, 1, 7) = b.budget_month
                   AND (b.category_id IS NULL OR t.category_id = b.category_id)
               ) AS spent_fils
        FROM budgets b LEFT JOIN categories c ON c.category_id = b.category_id
        WHERE b.business_id = ? AND b.budget_month = ?
        ORDER BY b.category_id IS NOT NULL, c.category_id
        """,
        (business_id, month),
    ).fetchall()


def budget_vs_actual(connection, business_id, months):
    """One row per budget target (overall first, then categories), added up
    over `months`. Only months that have a budget are counted."""
    totals = {}
    for month in months:
        for row in budgets_with_spending(connection, business_id, month):
            item = totals.setdefault(row["category_id"],
                                     {"row": row, "planned": 0, "spent": 0})
            item["planned"] += row["planned_amount_fils"]
            item["spent"] += row["spent_fils"]
    for item in totals.values():
        item["variance"], item["variance_pct"] = analytics.variance(item["spent"], item["planned"])
    # None (overall) sorts first, then by category id.
    return [totals[key] for key in sorted(totals, key=lambda k: -1 if k is None else k)]


def budget_total(rows):
    """Total planned vs actual: the overall budget if there is one, otherwise
    the category budgets added together. None if there are no budgets."""
    if not rows:
        return None
    if rows[0]["row"]["category_id"] is None:
        chosen = rows[:1]
    else:
        chosen = rows
    planned = sum(r["planned"] for r in chosen)
    spent = sum(r["spent"] for r in chosen)
    difference, percent = analytics.variance(spent, planned)
    return {"planned": planned, "spent": spent, "variance": difference, "variance_pct": percent}


def check_forecast_risk(connection, business_id):
    """Alert when this month's forecast expenses are above its overall budget.

    One alert per budget. An unread alert that is no longer true is removed.
    Returns the new alert texts.
    """
    # Imported here because dashboard.py also imports from this file.
    from app.routes.dashboard import make_forecast

    month = date.today().strftime("%Y-%m")
    budget = connection.execute(
        "SELECT * FROM budgets WHERE business_id = ? AND budget_month = ? "
        "AND category_id IS NULL",
        (business_id, month),
    ).fetchone()
    if budget is None:
        return []

    forecast = make_forecast(connection, business_id, "expense", month)
    at_risk = (forecast is not None
               and round(forecast["predicted"]) > budget["planned_amount_fils"])
    saved = connection.execute(
        "SELECT 1 FROM notifications WHERE budget_id = ? AND notif_type = 'forecast_risk'",
        (budget["budget_id"],),
    ).fetchone()

    new_alerts = []
    if at_risk and saved is None:
        connection.execute(
            "INSERT INTO notifications (business_id, budget_id, notif_type, message) "
            "VALUES (?, ?, 'forecast_risk', ?)",
            (business_id, budget["budget_id"],
             labels.alert_text(budget, "forecast_risk", "en")),
        )
        new_alerts.append(labels.alert_text(budget, "forecast_risk"))
    elif not at_risk:
        connection.execute(
            "DELETE FROM notifications WHERE budget_id = ? "
            "AND notif_type = 'forecast_risk' AND is_read = 0",
            (budget["budget_id"],),
        )
    connection.commit()
    return new_alerts


def check_alerts(connection, business_id, month):
    """Save a notification for every budget of `month` that reached a NEW level.

    Each level (75%, 90%, 100%) is saved once per budget; if a budget jumps
    straight to 100%, only 'exceeded' is saved. Returns the new alert texts
    (in the user's language) so the page can show them right away.
    """
    new_alerts = []
    for row in budgets_with_spending(connection, business_id, month):
        level = analytics.alert_level(row["spent_fils"], row["planned_amount_fils"],
                                      row["warning_pct"], row["critical_pct"])
        if level is None:
            continue
        saved = {r["notif_type"] for r in connection.execute(
            "SELECT notif_type FROM notifications WHERE budget_id = ?", (row["budget_id"],))}
        rank = analytics.ALERT_LEVELS.index(level)
        if any(analytics.ALERT_LEVELS.index(s) >= rank for s in saved if s in analytics.ALERT_LEVELS):
            continue  # this level (or a higher one) was already sent
        # `message` keeps an English copy for reading the database directly;
        # pages build the text in the user's language with labels.alert_text().
        connection.execute(
            "INSERT INTO notifications (business_id, budget_id, notif_type, message) "
            "VALUES (?, ?, ?, ?)",
            (business_id, row["budget_id"], level, labels.alert_text(row, level, "en")),
        )
        new_alerts.append(labels.alert_text(row, level))
    connection.commit()
    return new_alerts + check_forecast_risk(connection, business_id)


def get_budget(connection, business_id, budget_id):
    """One budget, only if it belongs to this business (else 404)."""
    row = connection.execute(
        "SELECT * FROM budgets WHERE budget_id = ? AND business_id = ?",
        (budget_id, business_id),
    ).fetchone()
    if row is None:
        abort(404)
    return row


def expense_categories(connection, business_id):
    return connection.execute(
        "SELECT * FROM categories WHERE business_id = ? AND category_type = 'expense' "
        "ORDER BY category_id",
        (business_id,),
    ).fetchall()


def read_form(connection, business_id):
    """Check the submitted form. Returns (values, error_key)."""
    category_id = request.form.get("category_id", "")
    month = request.form.get("budget_month", "")
    planned = to_fils(request.form.get("amount", ""))

    if category_id == "":
        category_id = None  # overall budget
    else:
        ok = connection.execute(
            "SELECT 1 FROM categories WHERE category_id = ? AND business_id = ? "
            "AND category_type = 'expense'",
            (category_id, business_id),
        ).fetchone()
        if ok is None:
            return None, "BUDGET_CATEGORY_INVALID"
        category_id = int(category_id)
    if valid_month(month) != month:
        return None, "BUDGET_MONTH_INVALID"
    if planned is None:
        return None, "TXN_AMOUNT_INVALID"
    return {"category_id": category_id, "budget_month": month, "planned": planned}, None


@bp.route("/budgets")
@login_required
def list_budgets():
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))

    month = valid_month(request.args.get("month"))
    connection = get_db_connection()
    try:
        rows = budgets_with_spending(connection, business_id, month)
    finally:
        connection.close()

    budgets = [{
        "row": r,
        "percent": analytics.percent_used(r["spent_fils"], r["planned_amount_fils"]),
        "level": analytics.alert_level(r["spent_fils"], r["planned_amount_fils"],
                                       r["warning_pct"], r["critical_pct"]),
    } for r in rows]
    return render_template("budgets.html", budgets=budgets, month=month)


def save_budget(budget=None):
    """Shared by add and edit: show the form, or check and save it."""
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))

    connection = get_db_connection()
    try:
        if budget is not None:
            budget = get_budget(connection, business_id, budget)
        categories = expense_categories(connection, business_id)
        if request.method == "POST":
            values, error = read_form(connection, business_id)
            if error is None:
                try:
                    if budget is None:
                        connection.execute(
                            "INSERT INTO budgets (business_id, category_id, budget_month, "
                            "planned_amount_fils) VALUES (?, ?, ?, ?)",
                            (business_id, values["category_id"], values["budget_month"],
                             values["planned"]),
                        )
                    else:
                        connection.execute(
                            "UPDATE budgets SET category_id = ?, budget_month = ?, "
                            "planned_amount_fils = ? WHERE budget_id = ? AND business_id = ?",
                            (values["category_id"], values["budget_month"], values["planned"],
                             budget["budget_id"], business_id),
                        )
                    connection.commit()
                except sqlite3.IntegrityError:
                    # Unique index: one budget per category (or overall) per month.
                    error = "BUDGET_DUPLICATE"
            if error is None:
                flash(labels.t("BUDGET_SAVED"), "success")
                for text in check_alerts(connection, business_id, values["budget_month"]):
                    flash(text, "warning")
                return redirect(url_for("budgets.list_budgets", month=values["budget_month"]))
            flash(labels.t(error), "danger")
    finally:
        connection.close()

    return render_template("budget_form.html", budget=budget, categories=categories,
                           month=valid_month(request.args.get("month")))


@bp.route("/budgets/new", methods=["GET", "POST"])
@login_required
def add_budget():
    return save_budget()


@bp.route("/budgets/<int:budget_id>/edit", methods=["GET", "POST"])
@login_required
def edit_budget(budget_id):
    return save_budget(budget_id)


@bp.route("/budgets/<int:budget_id>/delete", methods=["POST"])
@login_required
def delete_budget(budget_id):
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))

    connection = get_db_connection()
    try:
        budget = get_budget(connection, business_id, budget_id)
        # Its notifications point to it, so they go first.
        connection.execute("DELETE FROM notifications WHERE budget_id = ?", (budget_id,))
        connection.execute("DELETE FROM budgets WHERE budget_id = ? AND business_id = ?",
                           (budget_id, business_id))
        connection.commit()
    finally:
        connection.close()

    flash(labels.t("BUDGET_DELETED"), "info")
    return redirect(url_for("budgets.list_budgets", month=budget["budget_month"]))
