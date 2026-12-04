
from flask import (
    Blueprint,
    redirect,
    request,
    session,
    current_app,
    url_for,
)

language_bp = Blueprint("language", __name__)


@language_bp.route("/set/<language>")
def set_language(language):
    supported_languages = current_app.config["LANGUAGES"]

    if language in supported_languages:
        session["language"] = language

    return redirect(
        request.referrer or url_for("dashboard.dashboard")
    )


@language_bp.route("/currency/<currency>")
def set_currency(currency):
    supported_currencies = ("INR", "USD")

    if currency in supported_currencies:
        session["currency"] = currency

    return redirect(
        request.referrer or url_for("dashboard.dashboard")
    )
