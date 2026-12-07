
from datetime import date

import pytest
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.database import (
    User,
    CategoryDB,
    TransactionDB,
    BudgetDB,
)


@pytest.fixture
def second_integration_user(integration_app):
    """Create a second regular user for isolation tests."""

    user = User(
        username="seconduser",
        email="second@example.com",
        password_hash=generate_password_hash("SecondPassword123"),
        role="user",
    )

    db.session.add(user)
    db.session.commit()

    return user


def test_regular_user_cannot_create_category(
    authenticated_integration_client,
    integration_app,
):
    response = authenticated_integration_client.post(
        "/admin/categories",
        data={"name": "Unauthorized Category"},
    )

    assert response.status_code == 403

    with integration_app.app_context():
        category = db.session.execute(
            db.select(CategoryDB).where(
                CategoryDB.name == "Unauthorized Category"
            )
        ).scalar_one_or_none()

        assert category is None


def test_regular_user_cannot_delete_category(
    authenticated_integration_client,
    integration_app,
    integration_category,
):
    category_id = integration_category.id

    response = authenticated_integration_client.post(
        f"/admin/categories/{category_id}/delete"
    )

    assert response.status_code == 403

    with integration_app.app_context():
        category = db.session.get(CategoryDB, category_id)

        assert category is not None


def test_transaction_list_hides_another_users_transaction(
    authenticated_integration_client,
    integration_app,
    second_integration_user,
    integration_category,
):
    with integration_app.app_context():
        transaction = TransactionDB(
            user_id=second_integration_user.id,
            amount=750,
            category_id=integration_category.id,
            description="Private transaction belonging to another user",
            transaction_date=date(2026, 12, 1),
            type="expense",
        )

        db.session.add(transaction)
        db.session.commit()

    response = authenticated_integration_client.get("/transactions/")

    assert response.status_code == 200
    assert (
        b"Private transaction belonging to another user"
        not in response.data
    )


def test_user_cannot_edit_another_users_transaction(
    authenticated_integration_client,
    integration_app,
    second_integration_user,
    integration_category,
):
    with integration_app.app_context():
        transaction = TransactionDB(
            user_id=second_integration_user.id,
            amount=750,
            category_id=integration_category.id,
            description="Another user's transaction",
            transaction_date=date(2026, 12, 1),
            type="expense",
        )

        db.session.add(transaction)
        db.session.commit()
        transaction_id = transaction.id

    response = authenticated_integration_client.get(
        f"/transactions/edit/{transaction_id}"
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_transaction(
    authenticated_integration_client,
    integration_app,
    second_integration_user,
    integration_category,
):
    with integration_app.app_context():
        transaction = TransactionDB(
            user_id=second_integration_user.id,
            amount=750,
            category_id=integration_category.id,
            description="Protected transaction",
            transaction_date=date(2026, 12, 1),
            type="expense",
        )

        db.session.add(transaction)
        db.session.commit()
        transaction_id = transaction.id

    response = authenticated_integration_client.post(
        f"/transactions/delete/{transaction_id}"
    )

    assert response.status_code == 404

    with integration_app.app_context():
        transaction = db.session.get(
            TransactionDB,
            transaction_id,
        )

        assert transaction is not None


def test_user_cannot_view_another_users_budget(
    authenticated_integration_client,
    integration_app,
    second_integration_user,
    integration_category,
):
    with integration_app.app_context():
        budget = BudgetDB(
            user_id=second_integration_user.id,
            category_id=integration_category.id,
            month=12,
            year=2026,
            limit_amount=9876.54,
        )

        db.session.add(budget)
        db.session.commit()

    response = authenticated_integration_client.get("/budgets/")

    assert response.status_code == 200
    assert b"9876.54" not in response.data
    assert b"No budgets have been created yet." in response.data
