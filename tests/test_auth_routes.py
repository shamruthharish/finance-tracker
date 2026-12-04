
import pytest
from app.database import User
from app.extensions import db


@pytest.fixture
def auth_app(integration_app):
    return integration_app


def test_register_page_loads(integration_client):
    response = integration_client.get("/register")

    assert response.status_code == 200


def test_successful_registration(integration_client):
    response = integration_client.post(
        "/register",
        data={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "StrongPass123"
        }
    )

    assert response.status_code == 302

    with integration_client.application.app_context():
        user = db.session.execute(
            db.select(User).where(
                User.email == "newuser@example.com"
            )
        ).scalar_one_or_none()

        assert user is not None
        assert user.username == "newuser"
        assert user.role == "user"


def test_registration_requires_all_fields(integration_client):
    response = integration_client.post(
        "/register",
        data={
            "username": "",
            "email": "newuser@example.com",
            "password": "StrongPass123"
        }
    )

    assert response.status_code == 302
    assert "/register" in response.location


def test_registration_rejects_short_password(integration_client):
    response = integration_client.post(
        "/register",
        data={
            "username": "shortuser",
            "email": "short@example.com",
            "password": "123"
        }
    )

    assert response.status_code == 302

    with integration_client.application.app_context():
        user = db.session.execute(
            db.select(User).where(
                User.email == "short@example.com"
            )
        ).scalar_one_or_none()

        assert user is None


def test_registration_rejects_duplicate_email(
    integration_client,
    integration_user
):
    response = integration_client.post(
        "/register",
        data={
            "username": "anotheruser",
            "email": "integration@example.com",
            "password": "StrongPass123"
        }
    )

    assert response.status_code == 302


def test_login_page_loads(integration_client):
    response = integration_client.get("/login")

    assert response.status_code == 200


def test_successful_login(
    integration_client,
    integration_user
):
    response = integration_client.post(
        "/login",
        data={
            "email": "integration@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 302


def test_login_rejects_invalid_password(
    integration_client,
    integration_user
):
    response = integration_client.post(
        "/login",
        data={
            "email": "integration@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 200


def test_login_rejects_unknown_email(integration_client):
    response = integration_client.post(
        "/login",
        data={
            "email": "unknown@example.com",
            "password": "StrongPass123"
        }
    )

    assert response.status_code == 200


def test_logout_redirects_to_login(
    authenticated_integration_client
):
    response = authenticated_integration_client.post("/logout")

    assert response.status_code == 302
    assert "/login" in response.location
