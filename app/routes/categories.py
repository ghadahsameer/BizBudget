"""Categories page: list, add, rename (Phase 2).

No delete on purpose: transactions and budgets point to categories, so
deleting one would break them.
"""
from flask import (Blueprint, abort, flash, redirect, render_template, request,
                   session, url_for)

from app import labels
from app.db import get_db_connection
from app.routes.auth import login_required
from app.routes.business import get_business

bp = Blueprint("categories", __name__)

TYPES = ("income", "expense")
MAX_NAME = 50


def current_business_id():
    business = get_business(session["user_id"])
    return business["business_id"] if business else None


def get_categories(connection, business_id):
    return connection.execute(
        "SELECT * FROM categories WHERE business_id = ? ORDER BY category_id",
        (business_id,),
    ).fetchall()


def name_taken(categories, name, skip_id=None):
    """True if another category already shows this name (any case, any language).

    A default category counts with both its Arabic and English names, so a
    user can't add "Rent" next to "الإيجار".
    """
    wanted = name.casefold()
    for c in categories:
        if c["category_id"] == skip_id:
            continue
        names = {labels.category_name(c, lang).casefold() for lang in labels.LANGUAGES}
        if wanted in names:
            return True
    return False


def check_name(categories, name, skip_id=None):
    """Returns an error key, or None if the name is fine."""
    if not name:
        return "CATEGORY_NAME_REQUIRED"
    if len(name) > MAX_NAME:
        return "CATEGORY_NAME_TOO_LONG"
    if name_taken(categories, name, skip_id):
        return "CATEGORY_NAME_TAKEN"
    return None


@bp.route("/categories", methods=["GET", "POST"])
@login_required
def list_categories():
    """GET: show the list and the add form. POST: add a new category."""
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))

    connection = get_db_connection()
    try:
        categories = get_categories(connection, business_id)
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            category_type = request.form.get("category_type", "")
            error = check_name(categories, name)
            if error is None and category_type not in TYPES:
                error = "TXN_TYPE_REQUIRED"
            if error is None:
                # category_key stays NULL: the name is shown exactly as typed.
                connection.execute(
                    "INSERT INTO categories (business_id, category_name, category_type) "
                    "VALUES (?, ?, ?)",
                    (business_id, name, category_type),
                )
                connection.commit()
                flash(labels.t("CATEGORY_SAVED"), "success")
                return redirect(url_for("categories.list_categories"))
            flash(labels.t(error), "danger")
    finally:
        connection.close()

    return render_template("categories.html", categories=categories)


@bp.route("/categories/<int:category_id>/edit", methods=["GET", "POST"])
@login_required
def rename_category(category_id):
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))

    connection = get_db_connection()
    try:
        categories = get_categories(connection, business_id)
        category = next((c for c in categories if c["category_id"] == category_id), None)
        if category is None:
            abort(404)  # not found, or belongs to another business
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            error = check_name(categories, name, skip_id=category_id)
            if error is None:
                # A renamed default becomes a custom name (category_key = NULL),
                # so the page shows what the user typed in both languages.
                connection.execute(
                    "UPDATE categories SET category_name = ?, category_key = NULL "
                    "WHERE category_id = ? AND business_id = ?",
                    (name, category_id, business_id),
                )
                connection.commit()
                flash(labels.t("CATEGORY_SAVED"), "success")
                return redirect(url_for("categories.list_categories"))
            flash(labels.t(error), "danger")
    finally:
        connection.close()

    return render_template("category_form.html", category=category)
