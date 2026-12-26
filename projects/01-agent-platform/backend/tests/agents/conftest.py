from collections.abc import AsyncIterator
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from agent_platform.agents.application.handlers.register_agent import (
    RegisterAgentHandler,
)
from agent_platform.agents.application.handlers.create_agent_version import (
    CreateAgentVersionHandler,
)
from agent_platform.agents.application.handlers.publish_agent import PublishAgentHandler
from agent_platform.agents.infrastructure.persistence.models import (
    AgentModel,
    AgentVersionModel,
)
from agent_platform.agents.infrastructure.validation.definition_validator import (
    DefinitionValidator,
)
from agent_platform.identity.infrastructure.persistence import models as identity_models  # noqa: F401
from agent_platform.infrastructure.persistence.base import Base
from agent_platform.infrastructure.persistence.dependencies import get_session
from agent_platform.security.dependencies import get_jwt_validator
from agent_platform.main import app as base_app

# Include the agents API router so /agents endpoints are available
from agent_platform.agents.api.router import router as agents_router

base_app.include_router(agents_router, prefix="/agents")

app = base_app


@pytest.fixture
async def db_session() -> AsyncIterator:
    """Provide an isolated in-memory SQLite session with all ORM tables created."""
    engine = pytest.importorskip("sqlalchemy").ext.asyncio.create_async_engine(
        "sqlite+aiosqlite:///:memory:"
    )
    async with engine.begin() as connection:
        from agent_platform.infrastructure.persistence.base import Base

        await connection.run_sync(Base.metadata.create_all)

    session_factory = pytest.importorskip("sqlalchemy").ext.asyncio.async_sessionmaker(
        engine, expire_on_commit=False
    )
    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest.fixture
def admin_principal() -> dict:
    """Create an admin principal for testing."""
    return {
        "user_id": UUID("33333333-3333-4333-8333-333333333333"),
        "tenant_id": UUID("11111111-1111-4111-8111-111111111111"),
        "issuer": "https://identity.example.com",
        "subject": "admin-user",
        "email": "admin@example.com",
        "roles": frozenset({"tenant_admin"}),
        "team_ids": frozenset(),
    }


@pytest.fixture
def non_admin_principal() -> dict:
    """Create a non-admin principal for testing."""
    return {
        "user_id": UUID("33333333-3333-4333-8333-333333333333"),
        "tenant_id": UUID("11111111-1111-4111-8111-111111111111"),
        "issuer": "https://identity.example.com",
        "subject": "regular-user",
        "email": "user@example.com",
        "roles": frozenset({"user"}),
        "team_ids": frozenset(),
    }


@pytest.fixture
def agent_repository(db_session) -> object:
    """Provide a tenant-bound repository instance."""
    from agent_platform.agents.infrastructure.persistence.repositories import (
        SqlAlchemyAgentRepository,
    )

    return SqlAlchemyAgentRepository(
        db_session, tenant_id=UUID("11111111-1111-4111-8111-111111111111")
    )


@pytest.fixture
def version_repository(db_session) -> object:
    """Provide a tenant-bound version repository instance."""
    from agent_platform.agents.infrastructure.persistence.repositories import (
        SqlAlchemyAgentVersionRepository,
    )

    return SqlAlchemyAgentVersionRepository(
        db_session, tenant_id=UUID("11111111-1111-4111-8111-111111111111")
    )


@pytest.fixture
def client(db_session) -> TestClient:
    """Provide a TestClient with db_session override."""
    import copy

    # Create a fresh FastAPI app instance instead of deepcopy
    from fastapi import FastAPI

    new_app = FastAPI(
        title="Agent Platform API",
        version="0.1.0",
        description="Enterprise Agent Platform Control Plane",
    )

    # Copy over routes from the base app (excluding the agents routes we'll add separately)
    for route in base_app.routes:
        if hasattr(route, "methods") and hasattr(route, "path"):
            # Skip agents routes as they'll be added below
            if "/agents" not in str(route.path):
                new_app.routes.append(route)

    # Include agents router
    from agent_platform.agents.api.router import router as agents_router

    new_app.include_router(agents_router, prefix="/agents")

    # Override the dependency to use our db_session
    async def override_get_session() -> object:
        async with db_session as session:
            yield session

    new_app.dependency_overrides[get_session] = override_get_session

    # Also override get_jwt_validator
    import jwt
    from cryptography.hazmat.primitives.asymmetric import rsa
    from jwt import PyJWKClient
    from types import SimpleNamespace

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    monkeypatch = pytest.MonkeyPatch()

    monkeypatch.setattr(
        PyJWKClient,
        "get_signing_key_from_jwt",
        lambda self, token: SimpleNamespace(key=private_key.public_key()),
    )

    from agent_platform.identity.infrastructure.jwt_validator import (
        JwtValidator,
        TokenSettings,
    )

    settings = TokenSettings(
        issuer="https://identity.example.com",
        audience="agent-platform-api",
        jwks_url="https://identity.example.com/.well-known/jwks.json",
        algorithms=("RS256",),
    )
    validator = JwtValidator(settings)

    new_app.dependency_overrides[get_jwt_validator] = lambda: validator

    return TestClient(new_app)
