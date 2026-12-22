"""Notifications page: all budget alerts, newest first, with "mark as read" (Phase 3).

Alerts are created by budgets.check_alerts(); this page only shows them.
The text is built when shown (labels.alert_text), so it follows the language.
"""
from flask import Blueprint, flash, redirect, render_template, session, url_for

from app import labels
from app.db import get_db_connection
from app.routes.auth import login_required
from app.routes.business import get_business

bp = Blueprint("notifications", __name__)


def current_business_id():
    business = get_business(session["user_id"])
    return business["business_id"] if business else None


def unread_count(user_id):
    """Number of unread alerts for the navbar badge (0 if no business)."""
    business = get_business(user_id)
    if business is None:
        return 0
    connection = get_db_connection()
    try:
        return connection.execute(
            "SELECT COUNT(*) FROM notifications WHERE business_id = ? AND is_read = 0",
            (business["business_id"],),
        ).fetchone()[0]
    finally:
        connection.close()


@bp.route("/notifications")
@login_required
def list_notifications():
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))

    connection = get_db_connection()
    try:
        rows = connection.execute(
            "SELECT n.notification_id, n.notif_type, n.message, n.is_read, n.created_at, "
            "       b.budget_id, b.category_id, b.budget_month, b.warning_pct, b.critical_pct, "
            "       c.category_name, c.category_key "
            "FROM notifications n "
            "LEFT JOIN budgets b ON b.budget_id = n.budget_id "
            "LEFT JOIN categories c ON c.category_id = b.category_id "
            "WHERE n.business_id = ? "
            "ORDER BY n.is_read, n.notification_id DESC",
            (business_id,),
        ).fetchall()
    finally:
        connection.close()

    # Text in the user's language; the saved English message is only a fallback.
    items = [{
        "row": r,
        "text": labels.alert_text(r, r["notif_type"]) if r["budget_id"] else r["message"],
    } for r in rows]
    return render_template("notifications.html", items=items)


@bp.route("/notifications/<int:notification_id>/read", methods=["POST"])
@login_required
def mark_read(notification_id):
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))
    connection = get_db_connection()
    try:
        # business_id in the WHERE: nobody can mark another business's alert.
        connection.execute(
            "UPDATE notifications SET is_read = 1 WHERE notification_id = ? AND business_id = ?",
            (notification_id, business_id),
        )
        connection.commit()
    finally:
        connection.close()
    return redirect(url_for("notifications.list_notifications"))


@bp.route("/notifications/read-all", methods=["POST"])
@login_required
def mark_all_read():
    business_id = current_business_id()
    if business_id is None:
        return redirect(url_for("index"))
    connection = get_db_connection()
    try:
        connection.execute(
            "UPDATE notifications SET is_read = 1 WHERE business_id = ? AND is_read = 0",
            (business_id,),
        )
        connection.commit()
    finally:
        connection.close()
    flash(labels.t("NOTIFICATIONS_ALL_READ"), "info")
    return redirect(url_for("notifications.list_notifications"))
