"""Register, log in and log out."""
import sqlite3
from functools import wraps

from flask import (Blueprint, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from app import labels
from app.db import get_db_connection

bp = Blueprint("auth", __name__)

MIN_PASSWORD_LENGTH = 6


def login_required(view):
    """Put @login_required above a route to allow logged-in users only."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash(labels.LOGIN_REQUIRED, "warning")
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
    if not full_name or not email or len(password) < MIN_PASSWORD_LENGTH:
        flash(labels.REGISTER_MISSING_FIELDS, "danger")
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
        flash(labels.EMAIL_TAKEN, "danger")
        return render_template("register.html")
    finally:
        connection.close()

    flash(labels.REGISTER_SUCCESS, "success")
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
        flash(labels.LOGIN_FAILED, "danger")
        return render_template("login.html")

    session.clear()  # start a fresh session for the new user
    session["user_id"] = user["user_id"]
    session["user_name"] = user["full_name"]
    flash(labels.LOGIN_SUCCESS, "success")
    return redirect(url_for("index"))


@bp.route("/logout")
def logout():
    session.clear()
    flash(labels.LOGOUT_SUCCESS, "info")
    return redirect(url_for("auth.login"))
