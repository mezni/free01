import pytest
from fastapi.testclient import TestClient

from agent_platform.infrastructure.persistence.database import Database
from agent_platform.main import app


def test_liveness_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json()["status"] == "alive"


def test_liveness_returns_service_name() -> None:
    with TestClient(app) as client:
        response = client.get("/health/live")

    assert response.json()["service"] == "agent-platform"


@pytest.mark.parametrize(
    ("is_ready", "expected_status"),
    [(True, 200), (False, 503)],
)
def test_readiness_endpoint(
    monkeypatch: pytest.MonkeyPatch,
    is_ready: bool,
    expected_status: int,
) -> None:
    async def check_connection(self: Database) -> bool:
        return is_ready

    monkeypatch.setattr(Database, "check_connection", check_connection)

    with TestClient(app) as client:
        response = client.get("/health/ready")

    assert response.status_code == expected_status

    if is_ready:
        assert response.json() == {"status": "ready", "service": "agent-platform"}
    else:
        assert response.json() == {"detail": "Database is not ready"}
