"""Create and configure the Flask application."""
import os

from flask import Flask, render_template_string

from app import labels
from app.db import init_db


def create_app():
    app = Flask(__name__)

    # Signs the session cookie. Set SECRET_KEY in the environment for the demo;
    # the fallback is only for local development.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")

    # Create the tables if they don't exist yet (safe to run every start).
    init_db()

    # Register route files (Blueprints). Teammates add theirs here.
    from app.routes import auth
    app.register_blueprint(auth.bp)

    # Temporary home page. Replace it when the dashboard route is added.
    @app.route("/")
    def index():
        return render_template_string(
            '{% extends "base.html" %}'
            '{% block content %}<h4>{{ text }}</h4>{% endblock %}',
            text=labels.HELLO,
        )

    return app
