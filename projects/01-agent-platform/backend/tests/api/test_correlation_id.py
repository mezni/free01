from uuid import UUID, uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from agent_platform.api.middleware.correlation_id import (
    CorrelationIdMiddleware,
)


def create_test_app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(CorrelationIdMiddleware)

    @app.get("/test")
    async def test_endpoint() -> dict[str, str]:
        return {"status": "ok"}

    return app


def test_generates_correlation_id() -> None:
    with TestClient(create_test_app()) as client:
        response = client.get("/test")

    assert response.status_code == 200
    UUID(response.headers["X-Correlation-ID"])


def test_preserves_valid_correlation_id() -> None:
    correlation_id = str(uuid4())

    with TestClient(create_test_app()) as client:
        response = client.get(
            "/test",
            headers={"X-Correlation-ID": correlation_id},
        )

    assert response.headers["X-Correlation-ID"] == correlation_id


def test_replaces_invalid_correlation_id() -> None:
    with TestClient(create_test_app()) as client:
        response = client.get(
            "/test",
            headers={"X-Correlation-ID": "invalid-id"},
        )

    generated_id = response.headers["X-Correlation-ID"]

    assert generated_id != "invalid-id"
    UUID(generated_id)
