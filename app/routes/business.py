"""Business setup: create or edit the user's business (one per user)."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app import labels
from app.db import get_db_connection
from app.routes.auth import login_required

bp = Blueprint("business", __name__)


def get_business(user_id):
    """Return the user's business row, or None if they have not set one up."""
    connection = get_db_connection()
    try:
        return connection.execute(
            "SELECT * FROM businesses WHERE user_id = ?", (user_id,)
        ).fetchone()
    finally:
        connection.close()


@bp.route("/business", methods=["GET", "POST"])
@login_required
def setup():
    business = get_business(session["user_id"])

    if request.method == "GET":
        return render_template("business.html", business=business,
                               types=labels.business_types())

    name = request.form.get("name", "").strip()
    business_type = request.form.get("type", "")

    # Only accept a type from our list (the form could be edited by hand).
    if not name or business_type not in labels.business_types():
        flash(labels.t("BUSINESS_NAME_REQUIRED"), "danger")
        return render_template("business.html", business=business,
                               types=labels.business_types())

    connection = get_db_connection()
    try:
        if business is None:
            # First save: create the business and its default categories.
            cursor = connection.execute(
                "INSERT INTO businesses (user_id, business_name, business_type) VALUES (?, ?, ?)",
                (session["user_id"], name, business_type),
            )
            # Save each default with its key, so it can be shown in either
            # language; category_name keeps the Arabic name as a fallback.
            connection.executemany(
                "INSERT INTO categories (business_id, category_name, category_key, category_type) "
                "VALUES (?, ?, ?, ?)",
                [(cursor.lastrowid, labels.CATEGORY_NAMES["ar"][key], key, cat_type)
                 for key, cat_type in labels.DEFAULT_CATEGORIES],
            )
        else:
            connection.execute(
                "UPDATE businesses SET business_name = ?, business_type = ? "
                "WHERE business_id = ? AND user_id = ?",
                (name, business_type, business["business_id"], session["user_id"]),
            )
        connection.commit()
    finally:
        connection.close()

    flash(labels.t("BUSINESS_SAVED"), "success")
    return redirect(url_for("index"))
