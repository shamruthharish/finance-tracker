import os
from app.routes.goals import goals_bp
from flask import Flask, redirect, url_for, session
from app.extensions import db, login_manager, csrf, limiter, migrate, babel
from flask_babel import format_date
from flasgger import Swagger


def create_app(config_class=None):

    app = Flask(__name__)

    if config_class is None:
        from config import DevelopmentConfig
        config_class = DevelopmentConfig

    app.config.from_object(config_class)

    # Day 28: Sentry Error Tracking
    sentry_dsn = app.config.get("SENTRY_DSN")

    if sentry_dsn:
        import sentry_sdk
        from sentry_sdk.integrations.flask import FlaskIntegration

        sentry_sdk.init(
            dsn=sentry_dsn,
            integrations=[FlaskIntegration()],
            send_default_pii=False,
            traces_sample_rate=0.0,
            environment="development" if app.debug else "production",
        )
    from app.monitoring import register_metrics
    register_metrics(app)

    # Day 27: Swagger API Documentation
    Swagger(
        app,
        config={
            "headers": [],
            "specs": [
                {
                    "endpoint": "apispec_1",
                    "route": "/apispec_1.json",
                    "rule_filter": lambda rule: True,
                    "model_filter": lambda tag: True,
                }
            ],
            "static_url_path": "/flasgger_static",
            "swagger_ui": True,
            "specs_route": "/apidocs/"
        },
        template={
            "info": {
                "title": "Finance Tracker API",
                "description": "API documentation for Finance Tracker",
                "version": "1.0.0"
            },
            "basePath": "/"
        }
    )

    def get_locale():
        selected_language = session.get("language", "en")

        if selected_language in app.config["LANGUAGES"]:
            return selected_language

        return app.config["BABEL_DEFAULT_LOCALE"]

    babel.init_app(app, locale_selector=get_locale)
    app.jinja_env.globals["get_locale"] = get_locale
    from app.utils import format_money

    app.jinja_env.globals["format_money"] = format_money
    app.jinja_env.globals["format_date"] = format_date

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from app.database import User

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    csrf.init_app(app)
    limiter.init_app(app)

    # Import blueprints
    from app.routes.transactions import transactions_bp
    from app.routes.budget import budget_bp
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.file_operations import file_bp
    from app.routes.api import api_bp
    from app.routes.admin import admin_bp
    from app.routes.language import language_bp

    # Register blueprints
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(language_bp)
    app.register_blueprint(
        goals_bp,
        url_prefix="/goals"
    )
    app.register_blueprint(
        transactions_bp,
        url_prefix="/transactions"
    )

    app.register_blueprint(
        budget_bp,
        url_prefix="/budgets"
    )

    app.register_blueprint(auth_bp)

    # Day 16: CSV Import and Export
    app.register_blueprint(file_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(
        admin_bp,
        url_prefix="/admin"
    )
    @app.route("/")
    def home():
        return redirect(url_for("dashboard.dashboard"))

    # Day 18: Start background scheduler
    
    # Day 18: Start background scheduler
    from app.tasks.scheduler import start_scheduler, scheduler

    should_start_scheduler = (
        not app.testing
        and (
            not app.debug
            or os.environ.get("WERKZEUG_RUN_MAIN") == "true"
        )
    )

    if should_start_scheduler:
        start_scheduler(app)

        app.logger.info("Background scheduler initialized.")

        for job in scheduler.get_jobs():
            app.logger.info(
                "Scheduled job: %s | Next run: %s",
                job.id,
                job.next_run_time
            )
    return app
