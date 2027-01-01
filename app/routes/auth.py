"""Register, log in and log out."""
import re
import sqlite3
from functools import wraps

from flask import (Blueprint, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from app import labels
from app.db import get_db_connection

bp = Blueprint("auth", __name__)

MIN_PASSWORD_LENGTH = 8

# Simple email shape: something@something.something, no spaces.
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email):
    """True if the email looks like name@domain.com."""
    return len(email) <= 254 and EMAIL_PATTERN.match(email) is not None


def is_strong_password(password):
    """True if the password has 8+ characters with an uppercase letter,
    a lowercase letter, a digit and a special character (like ! or @)."""
    return (
        len(password) >= MIN_PASSWORD_LENGTH
        and re.search(r"[A-Z]", password) is not None
        and re.search(r"[a-z]", password) is not None
        and re.search(r"[0-9]", password) is not None
        and re.search(r"[^A-Za-z0-9]", password) is not None
    )


def login_required(view):
    """Put @login_required above a route to allow logged-in users only."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash(labels.t("LOGIN_REQUIRED"), "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    full_name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    # The browser checks these too, but never trust the browser alone.
    if not full_name or not email or not password:
        flash(labels.t("REGISTER_MISSING_FIELDS"), "danger")
        return render_template("register.html")
    if not is_valid_email(email):
        flash(labels.t("EMAIL_INVALID"), "danger")
        return render_template("register.html")
    if not is_strong_password(password):
        flash(labels.t("PASSWORD_WEAK"), "danger")
        return render_template("register.html")

    connection = get_db_connection()
    try:
        connection.execute(
            "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
            (full_name, email, generate_password_hash(password)),
        )
        connection.commit()
    except sqlite3.IntegrityError:
        # email is UNIQUE in schema.sql, so a second insert fails here
        flash(labels.t("EMAIL_TAKEN"), "danger")
        return render_template("register.html")
    finally:
        connection.close()

    flash(labels.t("REGISTER_SUCCESS"), "success")
    return redirect(url_for("auth.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    connection = get_db_connection()
    try:
        user = connection.execute(
            "SELECT user_id, full_name, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    finally:
        connection.close()

    # Same message for "no such email" and "wrong password", so nobody
    # can use the login page to find out which emails are registered.
    if user is None or not check_password_hash(user["password_hash"], password):
        flash(labels.t("LOGIN_FAILED"), "danger")
        return render_template("login.html")

    # Start a fresh session for the new user, but keep their language choice.
    language = session.get("language")
    session.clear()
    if language:
        session["language"] = language
    session["user_id"] = user["user_id"]
    session["user_name"] = user["full_name"]
    flash(labels.t("LOGIN_SUCCESS"), "success")
    return redirect(url_for("index"))


@bp.route("/logout")
def logout():
    language = session.get("language")
    session.clear()
    if language:
        session["language"] = language  # stay in the same language after logout
    flash(labels.t("LOGOUT_SUCCESS"), "info")
    return redirect(url_for("auth.login"))


@bp.route("/account", methods=["GET", "POST"])
@login_required
def account():
    """Show and update the logged-in user's name, email and password."""
    connection = get_db_connection()
    try:
        user = connection.execute(
            "SELECT full_name, email, password_hash FROM users WHERE user_id = ?",
            (session["user_id"],),
        ).fetchone()
        if request.method == "GET":
            return render_template("account.html", user=user)

        full_name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        current = request.form.get("current_password", "")
        new = request.form.get("new_password", "")  # empty = keep the old one

        error = account_error(user, full_name, email, current, new)
        if error:
            flash(labels.t(error), "danger")
            return render_template("account.html", user=user)

        password_hash = generate_password_hash(new) if new else user["password_hash"]
        try:
            connection.execute(
                "UPDATE users SET full_name = ?, email = ?, password_hash = ? "
                "WHERE user_id = ?",
                (full_name, email, password_hash, session["user_id"]),
            )
            connection.commit()
        except sqlite3.IntegrityError:  # another user already has this email
            flash(labels.t("EMAIL_TAKEN"), "danger")
            return render_template("account.html", user=user)
    finally:
        connection.close()

    session["user_name"] = full_name
    flash(labels.t("ACCOUNT_SAVED"), "success")
    return redirect(url_for("auth.account"))


def account_error(user, full_name, email, current, new):
    """The label key of the first problem in the account form, or None."""
    if not full_name or not email or not current:
        return "REGISTER_MISSING_FIELDS"
    if not check_password_hash(user["password_hash"], current):
        return "CURRENT_PASSWORD_WRONG"
    if not is_valid_email(email):
        return "EMAIL_INVALID"
    if new and not is_strong_password(new):
        return "PASSWORD_WEAK"
    return None
