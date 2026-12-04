
import pytest

from app.database import (
    User,
    CategoryDB,
    BudgetDB,
    AuditLog,
)
from app.extensions import db


def test_admin_dashboard_loads(admin_integration_client):
    response = admin_integration_client.get("/admin/")

    assert response.status_code == 200
    assert b"Administrator" in response.data


def test_regular_user_cannot_access_admin(
    authenticated_integration_client
):
    response = authenticated_integration_client.get("/admin/")

    assert response.status_code == 403


def test_admin_users_page_loads(admin_integration_client):
    response = admin_integration_client.get("/admin/users")

    assert response.status_code == 200


def test_admin_categories_page_loads(admin_integration_client):
    response = admin_integration_client.get("/admin/categories")

    assert response.status_code == 200


def test_admin_can_create_category(admin_integration_client):
    response = admin_integration_client.post(
        "/admin/categories",
        data={"name": "Healthcare"}
    )

    assert response.status_code == 302

    with admin_integration_client.application.app_context():
        category = db.session.execute(
            db.select(CategoryDB).where(
                CategoryDB.name == "Healthcare"
            )
        ).scalar_one_or_none()

        assert category is not None

        audit = db.session.execute(
            db.select(AuditLog).where(
                AuditLog.action == "CATEGORY_CREATED"
            )
        ).scalar_one_or_none()

        assert audit is not None


def test_admin_rejects_duplicate_category(
    admin_integration_client,
    integration_category
):
    response = admin_integration_client.post(
        "/admin/categories",
        data={"name": "Integration Food"}
    )

    assert response.status_code == 302


def test_admin_cannot_create_empty_category(admin_integration_client):
    response = admin_integration_client.post(
        "/admin/categories",
        data={"name": ""}
    )

    assert response.status_code == 302


def test_admin_can_update_user_role(
    admin_integration_client,
    integration_user
):
    response = admin_integration_client.post(
        f"/admin/users/{integration_user.id}/role",
        data={"role": "admin"}
    )

    assert response.status_code == 302

    with admin_integration_client.application.app_context():
        user = db.session.get(User, integration_user.id)

        assert user.role == "admin"


def test_admin_cannot_remove_own_admin_role(
    admin_integration_client,
    integration_admin
):
    response = admin_integration_client.post(
        f"/admin/users/{integration_admin.id}/role",
        data={"role": "user"}
    )

    assert response.status_code == 302

    with admin_integration_client.application.app_context():
        admin = db.session.get(User, integration_admin.id)

        assert admin.role == "admin"


def test_admin_budgets_page_loads(admin_integration_client):
    response = admin_integration_client.get("/admin/budgets")

    assert response.status_code == 200


def test_admin_audit_logs_page_loads(admin_integration_client):
    response = admin_integration_client.get("/admin/audit-logs")

    assert response.status_code == 200


def test_admin_cannot_access_unknown_user(admin_integration_client):
    response = admin_integration_client.post(
        "/admin/users/9999/role",
        data={"role": "admin"}
    )

    assert response.status_code == 404


def test_admin_rejects_invalid_role(
    admin_integration_client,
    integration_user
):
    response = admin_integration_client.post(
        f"/admin/users/{integration_user.id}/role",
        data={"role": "superuser"}
    )

    assert response.status_code == 302

def test_admin_can_delete_unused_category(admin_integration_client, integration_app):
    with integration_app.app_context():
        category = CategoryDB(name="Unused Category")
        db.session.add(category)
        db.session.commit()
        category_id = category.id

    response = admin_integration_client.post(
        f"/admin/categories/{category_id}/delete"
    )

    assert response.status_code == 302

    with integration_app.app_context():
        category = db.session.get(CategoryDB, category_id)
        assert category is None

        audit = db.session.execute(
            db.select(AuditLog).where(
                AuditLog.action == "CATEGORY_DELETED"
            )
        ).scalar_one_or_none()
        assert audit is not None


def test_admin_cannot_delete_category_with_budget(
    admin_integration_client,
    integration_app,
    integration_user,
    integration_category,
):
    with integration_app.app_context():
        budget = BudgetDB(
            user_id=integration_user.id,
            category_id=integration_category.id,
            month=12,
            year=2026,
            limit_amount=500.0,
        )
        db.session.add(budget)
        db.session.commit()
        category_id = integration_category.id

    response = admin_integration_client.post(
        f"/admin/categories/{category_id}/delete"
    )

    assert response.status_code == 302

    with integration_app.app_context():
        category = db.session.get(CategoryDB, category_id)
        assert category is not None


def test_admin_can_reset_budget(
    admin_integration_client,
    integration_app,
    integration_user,
    integration_category,
):
    with integration_app.app_context():
        budget = BudgetDB(
            user_id=integration_user.id,
            category_id=integration_category.id,
            month=12,
            year=2026,
            limit_amount=500.0,
        )
        db.session.add(budget)
        db.session.commit()
        budget_id = budget.id

    response = admin_integration_client.post(
        f"/admin/budgets/{budget_id}/reset",
        data={"limit_amount": "750"},
    )

    assert response.status_code == 302

    with integration_app.app_context():
        budget = db.session.get(BudgetDB, budget_id)
        assert budget.limit_amount == 750.0

        audit = db.session.execute(
            db.select(AuditLog).where(
                AuditLog.action == "BUDGET_RESET"
            )
        ).scalar_one_or_none()
        assert audit is not None


def test_admin_rejects_invalid_budget_amount(
    admin_integration_client,
    integration_app,
    integration_user,
    integration_category,
):
    with integration_app.app_context():
        budget = BudgetDB(
            user_id=integration_user.id,
            category_id=integration_category.id,
            month=12,
            year=2026,
            limit_amount=500.0,
        )
        db.session.add(budget)
        db.session.commit()
        budget_id = budget.id

    response = admin_integration_client.post(
        f"/admin/budgets/{budget_id}/reset",
        data={"limit_amount": "-100"},
    )

    assert response.status_code == 302

    with integration_app.app_context():
        budget = db.session.get(BudgetDB, budget_id)
        assert budget.limit_amount == 500.0
