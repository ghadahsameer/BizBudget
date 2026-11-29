import sqlite3
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db, init_db

app = Flask(__name__)
app.secret_key = "change-this-before-the-demo"   # needed for sessions

init_db()   # creates tables if they don't exist yet
BUSINESS_TYPES = [
    "Retail shop", "Home-based business", "Café / Restaurant",
    "Online store", "Service business", "Other",
]

DEFAULT_CATEGORIES = [
    ("Rent", "expense"), ("Salaries", "expense"), ("Utilities", "expense"),
    ("Supplies", "expense"), ("Marketing", "expense"), ("Other expenses", "expense"),
    ("Sales", "income"), ("Services", "income"), ("Other income", "income"),
]


def get_business(user_id):
    db = get_db()
    biz = db.execute("SELECT * FROM businesses WHERE user_id = ?", (user_id,)).fetchone()
    db.close()
    return biz


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or not email or len(password) < 6:
            flash("Fill in all fields. Password must be at least 6 characters.", "danger")
            return render_template("register.html")

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(password)),
            )
            db.commit()
        except sqlite3.IntegrityError:
            flash("That email is already registered.", "danger")
            return render_template("register.html")
        finally:
            db.close()

        flash("Account created. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        db.close()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Wrong email or password.", "danger")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    biz = get_business(session["user_id"])
    if biz is None:
        flash("Set up your business first.", "info")
        return redirect(url_for("business"))
    return render_template("dashboard.html", business=biz)


@app.route("/business", methods=["GET", "POST"])
@login_required
def business():
    biz = get_business(session["user_id"])

    if request.method == "POST":
        name = request.form["name"].strip()
        btype = request.form["type"]

        if not name:
            flash("Business name is required.", "danger")
            return render_template("business.html", business=biz, types=BUSINESS_TYPES)

        db = get_db()
        if biz is None:
            cur = db.execute(
                "INSERT INTO businesses (user_id, name, type) VALUES (?, ?, ?)",
                (session["user_id"], name, btype),
            )
            db.executemany(
                "INSERT INTO categories (business_id, name, type) VALUES (?, ?, ?)",
                [(cur.lastrowid, n, t) for n, t in DEFAULT_CATEGORIES],
            )
        else:
            db.execute(
                "UPDATE businesses SET name = ?, type = ? WHERE id = ?",
                (name, btype, biz["id"]),
            )
        db.commit()
        db.close()

        flash("Business saved.", "success")
        return redirect(url_for("dashboard"))

    return render_template("business.html", business=biz, types=BUSINESS_TYPES)


if __name__ == "__main__":
    app.run(debug=True)