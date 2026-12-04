
from datetime import date
from decimal import Decimal

import pytest

from app.database import SavingsGoal
from app.extensions import db


def test_goals_page_loads(authenticated_integration_client):
    response = authenticated_integration_client.get("/goals/")

    assert response.status_code == 200


def test_goals_page_requires_login(integration_client):
    response = integration_client.get("/goals/")

    assert response.status_code == 302
    assert "/login" in response.location


def test_successful_goal_creation(authenticated_integration_client):
    response = authenticated_integration_client.post(
        "/goals/add",
        data={
            "name": "Laptop Fund",
            "target": "50000",
            "deadline": "2030-12-31",
        },
    )

    assert response.status_code == 302

    with authenticated_integration_client.application.app_context():
        goal = db.session.execute(
            db.select(SavingsGoal).where(
                SavingsGoal.name == "Laptop Fund"
            )
        ).scalar_one_or_none()

        assert goal is not None
        assert goal.target == Decimal("50000")
        assert goal.current == Decimal("0.00")
        assert goal.deadline == date(2030, 12, 31)


@pytest.mark.parametrize("name", ["", "   ", "A" * 101])
def test_goal_creation_rejects_invalid_name(
    authenticated_integration_client,
    name,
):
    response = authenticated_integration_client.post(
        "/goals/add",
        data={
            "name": name,
            "target": "50000",
            "deadline": "2030-12-31",
        },
    )

    assert response.status_code == 302

    with authenticated_integration_client.application.app_context():
        goal = db.session.execute(
            db.select(SavingsGoal).where(SavingsGoal.name == name.strip())
        ).scalar_one_or_none()

        assert goal is None


@pytest.mark.parametrize(
    "target",
    ["abc", "0", "-100", "NaN", "Infinity"],
)
def test_goal_creation_rejects_invalid_target(
    authenticated_integration_client,
    target,
):
    response = authenticated_integration_client.post(
        "/goals/add",
        data={
            "name": "Invalid Goal",
            "target": target,
            "deadline": "2030-12-31",
        },
    )

    assert response.status_code == 302

    with authenticated_integration_client.application.app_context():
        goal = db.session.execute(
            db.select(SavingsGoal).where(
                SavingsGoal.name == "Invalid Goal"
            )
        ).scalar_one_or_none()

        assert goal is None


def test_goal_creation_rejects_invalid_deadline(
    authenticated_integration_client,
):
    response = authenticated_integration_client.post(
        "/goals/add",
        data={
            "name": "Invalid Deadline Goal",
            "target": "50000",
            "deadline": "not-a-date",
        },
    )

    assert response.status_code == 302

    with authenticated_integration_client.application.app_context():
        goal = db.session.execute(
            db.select(SavingsGoal).where(
                SavingsGoal.name == "Invalid Deadline Goal"
            )
        ).scalar_one_or_none()

        assert goal is None


def test_users_only_see_their_own_goals(
    authenticated_integration_client,
    integration_admin,
):
    with authenticated_integration_client.application.app_context():
        other_goal = SavingsGoal(
            user_id=integration_admin.id,
            name="Another User Goal",
            target=Decimal("10000"),
            current=Decimal("0.00"),
            deadline=date(2030, 12, 31),
        )
        db.session.add(other_goal)
        db.session.commit()

    response = authenticated_integration_client.get("/goals/")

    assert response.status_code == 200
    assert b"Another User Goal" not in response.data
