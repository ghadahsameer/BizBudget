"""Create and configure the Flask application."""
import os

from flask import Flask, flash, redirect, render_template_string, session, url_for

from app import labels, money
from app.db import init_db


def create_app():
    app = Flask(__name__)

    # Signs the session cookie. Set SECRET_KEY in the environment for the demo;
    # the fallback is only for local development.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")

    # Pages show money with {{ amount_fils | jod }} -> "1,234.500".
    app.jinja_env.filters["jod"] = money.format_jod

    # Create the tables if they don't exist yet (safe to run every start).
    init_db()

    # Register route files (Blueprints). Teammates add theirs here.
    from app.routes import auth, business
    app.register_blueprint(auth.bp)
    app.register_blueprint(business.bp)

    # Temporary home page. Replace it when the dashboard route is added.
    @app.route("/")
    def index():
        # A logged-in user with no business must set one up first.
        if "user_id" in session and business.get_business(session["user_id"]) is None:
            flash(labels.BUSINESS_SETUP_FIRST, "info")
            return redirect(url_for("business.setup"))
        return render_template_string(
            '{% extends "base.html" %}'
            '{% block content %}<h4>{{ text }}</h4>{% endblock %}',
            text=labels.HELLO,
        )

    return app
