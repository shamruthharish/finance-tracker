
from pathlib import Path
from decouple import config as env

BASE_DIR = Path(__file__).resolve().parent


class Config:
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    UPLOAD_FOLDER = BASE_DIR / "uploads"
    ALLOWED_EXTENSIONS = {"csv"}

    # Load secret key from .env
    SECRET_KEY = env("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = (
        f"sqlite:///{BASE_DIR / 'finance_tracker.db'}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
