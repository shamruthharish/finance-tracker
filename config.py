
from pathlib import Path
from decouple import config as env

BASE_DIR = Path(__file__).resolve().parent


class Config:
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    UPLOAD_FOLDER = BASE_DIR / "uploads"
    ALLOWED_EXTENSIONS = {"csv"}

    SECRET_KEY = env("SECRET_KEY")

    # Use DATABASE_URL when provided.
    # Otherwise, use the existing local SQLite database.
    SQLALCHEMY_DATABASE_URI = env(
        "DATABASE_URL",
        default=f"sqlite:///{BASE_DIR / 'finance_tracker.db'}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Rate-limit storage
    RATELIMIT_STORAGE_URI = env(
        "RATELIMIT_STORAGE_URI",
        default="memory://"
    )


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
