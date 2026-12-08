
from pathlib import Path
from decouple import config as env

BASE_DIR = Path(__file__).resolve().parent


class Config:
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    UPLOAD_FOLDER = BASE_DIR / "uploads"
    ALLOWED_EXTENSIONS = {"csv"}

    LANGUAGES = {
        "en": "English",
        "ta": "தமிழ்"
    }

    BABEL_DEFAULT_LOCALE = "en"
    BABEL_DEFAULT_TIMEZONE = "Asia/Kolkata"
    BABEL_TRANSLATION_DIRECTORIES = str(BASE_DIR / "translations")

    SECRET_KEY = env("SECRET_KEY")
    SENTRY_DSN = env("SENTRY_DSN", default="")

    DATABASE_URL = env(
        "DATABASE_URL",
        default=f"sqlite:///{BASE_DIR / 'finance_tracker.db'}"
    )

    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace(
            "postgres://",
            "postgresql+psycopg://",
            1
        )
    elif DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = DATABASE_URL.replace(
            "postgresql://",
            "postgresql+psycopg://",
            1
        )

    SQLALCHEMY_DATABASE_URI = DATABASE_URL

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    RATELIMIT_STORAGE_URI = env(
        "RATELIMIT_STORAGE_URI",
        default="memory://"
    )


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False

    SESSION_COOKIE_SECURE = env(
        "SESSION_COOKIE_SECURE",
        default=True,
        cast=bool
    )
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
