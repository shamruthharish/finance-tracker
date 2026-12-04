
import pytest

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.database import User, CategoryDB
from config import TestingConfig


@pytest.fixture
def integration_app():
    """Create an isolated Flask application for integration tests."""

    app = create_app(TestingConfig)

    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        RATELIMIT_ENABLED=False,
    )

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def integration_client(integration_app):
    """Create an unauthenticated test client."""

    return integration_app.test_client()


@pytest.fixture
def integration_user(integration_app):
    """Create a regular test user."""

    user = User(
        username="integrationuser",
        email="integration@example.com",
        password_hash=generate_password_hash("TestPassword123"),
        role="user",
    )

    db.session.add(user)
    db.session.commit()

    return user


@pytest.fixture
def integration_admin(integration_app):
    """Create an administrator test user."""

    admin = User(
        username="integrationadmin",
        email="admin@example.com",
        password_hash=generate_password_hash("AdminPassword123"),
        role="admin",
    )

    db.session.add(admin)
    db.session.commit()

    return admin


@pytest.fixture
def integration_category(integration_app):
    """Create a test category."""

    category = CategoryDB(name="Integration Food")

    db.session.add(category)
    db.session.commit()

    return category


@pytest.fixture
def authenticated_integration_client(
    integration_app,
    integration_user
):
    """Create a test client logged in as a regular user."""

    client = integration_app.test_client()

    response = client.post(
        "/login",
        data={
            "email": "integration@example.com",
            "password": "TestPassword123",
        },
    )

    assert response.status_code == 302

    return client


@pytest.fixture
def admin_integration_client(
    integration_app,
    integration_admin
):
    """Create a test client logged in as an administrator."""

    client = integration_app.test_client()

    response = client.post(
        "/login",
        data={
            "email": "admin@example.com",
            "password": "AdminPassword123",
        },
    )

    assert response.status_code == 302

    return client
