"""Create and configure the Flask application."""
import os

from flask import Flask, flash, render_template_string

from app import labels


def create_app():
    app = Flask(__name__)

    # Signs the session cookie. Set SECRET_KEY in the environment for the demo;
    # the fallback is only for local development.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")

    # Temporary page to check that base.html works.
    # Replace it when the auth and dashboard routes are added.
    @app.route("/")
    def index():
        flash(labels.WELCOME, "success")
        return render_template_string(
            '{% extends "base.html" %}'
            '{% block content %}<h4>{{ text }}</h4>{% endblock %}',
            text=labels.HELLO,
        )

    return app
