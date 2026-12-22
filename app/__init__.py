"""Create and configure the Flask application."""
import os
from urllib.parse import urlparse

from flask import (Flask, flash, redirect, render_template, render_template_string,
                   request, session, url_for)

from app import labels, money
from app.db import init_db


def create_app():
    app = Flask(__name__)

    # Signs the session cookie. Set SECRET_KEY in the environment for the demo;
    # the fallback is only for local development.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")

    # Pages show money with {{ amount_fils | jod }} -> "1,234.500".
    app.jinja_env.filters["jod"] = money.format_jod

    # Every template can use t("KEY"), category_name(row), lang and dir.
    @app.context_processor
    def language_helpers():
        language = labels.current_language()
        return {
            "t": labels.t,
            "category_name": labels.category_name,
            "budget_name": labels.budget_name,
            "lang": language,
            "dir": labels.DIRECTIONS[language],
            # Unread alerts for the navbar badge (only for logged-in users).
            "unread_alerts": notifications.unread_count(session["user_id"])
                             if "user_id" in session else 0,
        }

    # Create the tables if they don't exist yet (safe to run every start).
    init_db()

    # Register route files (Blueprints). Teammates add theirs here.
    from app.routes import (auth, budgets, business, categories, dashboard,
                            notifications, reports, transactions)
    app.register_blueprint(auth.bp)
    app.register_blueprint(business.bp)
    app.register_blueprint(transactions.bp)
    app.register_blueprint(budgets.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(categories.bp)
    app.register_blueprint(notifications.bp)
    app.register_blueprint(reports.bp)

    # Home page: visitors see a welcome page; logged-in users go to the dashboard.
    @app.route("/")
    def index():
        # A logged-in user with no business must set one up first.
        if "user_id" in session and business.get_business(session["user_id"]) is None:
            flash(labels.t("BUSINESS_SETUP_FIRST"), "info")
            return redirect(url_for("business.setup"))
        if "user_id" in session:
            return redirect(url_for("dashboard.dashboard"))
        return render_template_string(
            '{% extends "base.html" %}'
            '{% block content %}'
            '<div class="card p-5 mx-auto text-center" style="max-width: 640px;">'
            '<h3 class="mb-3">{{ t("HELLO") }}</h3>'
            '<p class="text-muted mb-4">{{ t("HELLO_TEXT") }}</p>'
            '<div class="d-flex gap-2 justify-content-center">'
            '<a class="btn btn-primary" href="{{ url_for(\'auth.login\') }}">{{ t("NAV_LOGIN") }}</a>'
            '<a class="btn btn-outline-primary" href="{{ url_for(\'auth.register\') }}">{{ t("NAV_REGISTER") }}</a>'
            '</div></div>'
            '{% endblock %}'
        )

    # Switch the whole site to Arabic or English, then go back to the same page.
    @app.route("/language/<code>")
    def set_language(code):
        if code in labels.LANGUAGES:
            session["language"] = code
        # Only go back to a page on our own site (never to another website).
        back = request.referrer
        if not back or urlparse(back).netloc != request.host:
            back = url_for("index")
        return redirect(back)

    # Error pages in the user's language instead of Flask's default English ones.
    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("error.html", code=404, message=labels.t("PAGE_NOT_FOUND")), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("error.html", code=500, message=labels.t("SERVER_ERROR")), 500

    return app
