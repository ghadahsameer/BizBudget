"""Transactions: list by month, add, edit, delete (Phase 2)."""
from datetime import date

from flask import (Blueprint, abort, flash, redirect, render_template, request,
                   session, url_for)

from app import labels
from app.db import get_db_connection
from app.money import to_fils
from app.routes.auth import login_required
from app.routes.business import get_business

bp = Blueprint("transactions", __name__)

TYPES = ("income", "expense")
MAX_DESCRIPTION = 200


def current_business_id():
    """The logged-in user's business id, or None if they have not set one up."""
    business = get_business(session["user_id"])
    return business["business_id"] if business else None


def valid_month(text):
    """'2026-12' -> '2026-12'; anything else -> this month."""
    try:
        date.fromisoformat(f"{text}-01")
        return text
    except (TypeError, ValueError):
        return date.today().strftime("%Y-%m")


def get_categories(connection, business_id):
    return connection.execute(
        "SELECT * FROM categories WHERE business_id = ? ORDER BY category_type, category_id",
        (business_id,),
    ).fetchall()


def get_transaction(connection, business_id, transaction_id):
    """One transaction, only if it belongs to this business (else 404)."""
    row = connection.execute(
        "SELECT * FROM transactions WHERE transaction_id = ? AND business_id = ?",
        (transaction_id, business_id),
    ).fetchone()
    if row is None:
        abort(404)
    return row


def read_form(connection, business_id):
    """Check the submitted form. Returns (values, error_key)."""
    txn_type = request.form.get("txn_type", "")
    category_id = request.form.get("category_id", "")
    amount_fils = to_fils(request.form.get("amount", ""))
    txn_date = request.form.get("txn_date", "")
    description = request.form.get("description", "").strip()

    if txn_type not in TYPES:
        return None, "TXN_TYPE_REQUIRED"
    # The category must belong to this business and match income/expense.
    category = connection.execute(
        "SELECT category_type FROM categories WHERE category_id = ? AND business_id = ?",
        (category_id, business_id),
    ).fetchone()
    if category is None or category["category_type"] != txn_type:
        return None, "TXN_CATEGORY_INVALID"
    if amount_fils is None:
        return None, "TXN_AMOUNT_INVALID"
    try:
        date.fromisoformat(txn_date)
    except ValueError:
        return None, "TXN_DATE_INVALID"
    if len(description) > MAX_DESCRIPTION:
        return None, "TXN_DESCRIPTION_TOO_LONG"

    return {
        "txn_type": txn_type,
        "category_id": int(category_id),
        "amount_fils": amount_fils,
        "txn_date": txn_date,
        "description": description,
    }, None


def flash_new_alerts(connection, business_id, month):
    """After a change, check the month's budgets and show any new alert."""
    # Imported here because budgets.py also imports from this file.
    from app.routes.budgets import check_alerts
    for text in check_alerts(connection, business_id, month):
        flash(text, "warning")


@bp.route("/transactions")
@login_required
def list_transactions():
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))  # index sends them to business setup

    month = valid_month(request.args.get("month"))
    connection = get_db_connection()
    try:
        rows = connection.execute(
            "SELECT t.*, c.category_name, c.category_key "
            "FROM transactions t JOIN categories c ON c.category_id = t.category_id "
            "WHERE t.business_id = ? AND substr(t.txn_date, 1, 7) = ? "
            "ORDER BY t.txn_date DESC, t.transaction_id DESC",
            (business_id, month),
        ).fetchall()
    finally:
        connection.close()

    income = sum(r["amount_fils"] for r in rows if r["txn_type"] == "income")
    expense = sum(r["amount_fils"] for r in rows if r["txn_type"] == "expense")
    return render_template("transactions.html", rows=rows, month=month,
                           income=income, expense=expense, net=income - expense)


@bp.route("/transactions/new", methods=["GET", "POST"])
@login_required
def add_transaction():
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))

    connection = get_db_connection()
    try:
        categories = get_categories(connection, business_id)
        if request.method == "POST":
            values, error = read_form(connection, business_id)
            if error is None:
                connection.execute(
                    "INSERT INTO transactions (business_id, category_id, txn_type, amount_fils, "
                    "txn_date, description) VALUES (?, ?, ?, ?, ?, ?)",
                    (business_id, values["category_id"], values["txn_type"],
                     values["amount_fils"], values["txn_date"], values["description"]),
                )
                connection.commit()
                flash(labels.t("TXN_SAVED"), "success")
                flash_new_alerts(connection, business_id, values["txn_date"][:7])
                return redirect(url_for("transactions.list_transactions",
                                        month=values["txn_date"][:7]))
            flash(labels.t(error), "danger")
    finally:
        connection.close()

    # GET, or POST with an error: show the form (it keeps what was typed).
    return render_template("transaction_form.html", categories=categories,
                           txn=None, today=date.today().isoformat())


@bp.route("/transactions/<int:transaction_id>/edit", methods=["GET", "POST"])
@login_required
def edit_transaction(transaction_id):
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))

    connection = get_db_connection()
    try:
        txn = get_transaction(connection, business_id, transaction_id)
        categories = get_categories(connection, business_id)
        if request.method == "POST":
            values, error = read_form(connection, business_id)
            if error is None:
                connection.execute(
                    "UPDATE transactions SET category_id = ?, txn_type = ?, amount_fils = ?, "
                    "txn_date = ?, description = ? WHERE transaction_id = ? AND business_id = ?",
                    (values["category_id"], values["txn_type"], values["amount_fils"],
                     values["txn_date"], values["description"], transaction_id, business_id),
                )
                connection.commit()
                flash(labels.t("TXN_SAVED"), "success")
                flash_new_alerts(connection, business_id, values["txn_date"][:7])
                return redirect(url_for("transactions.list_transactions",
                                        month=values["txn_date"][:7]))
            flash(labels.t(error), "danger")
    finally:
        connection.close()

    return render_template("transaction_form.html", categories=categories,
                           txn=txn, today=date.today().isoformat())


@bp.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
@login_required
def delete_transaction(transaction_id):
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))

    connection = get_db_connection()
    try:
        txn = get_transaction(connection, business_id, transaction_id)
        connection.execute(
            "DELETE FROM transactions WHERE transaction_id = ? AND business_id = ?",
            (transaction_id, business_id),
        )
        connection.commit()
        flash_new_alerts(connection, business_id, txn["txn_date"][:7])
    finally:
        connection.close()

    flash(labels.t("TXN_DELETED"), "info")
    return redirect(url_for("transactions.list_transactions", month=txn["txn_date"][:7]))
