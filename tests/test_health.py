
from unittest.mock import patch

from sqlalchemy.exc import OperationalError

from app.extensions import db


def test_health_endpoint_reports_database_connected(integration_client):
    response = integration_client.get("/api/health")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert "uptime_seconds" in data
    assert isinstance(data["uptime_seconds"], int)


def test_health_endpoint_reports_database_unavailable(integration_client):
    with patch.object(
        db.session,
        "execute",
        side_effect=OperationalError(
            "SELECT 1",
            {},
            Exception("Database unavailable"),
        ),
    ):
        response = integration_client.get("/api/health")

    assert response.status_code == 503

    data = response.get_json()

    assert data["status"] == "unhealthy"
    assert data["database"] == "disconnected"
    assert "uptime_seconds" in data
    assert isinstance(data["uptime_seconds"], int)
