from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI
from fastapi.testclient import TestClient
from jwt import PyJWKClient
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.api.exception_handlers import register_exception_handlers
from agent_platform.identity.infrastructure.jwt_validator import (
    JwtValidator,
    TokenSettings,
)
from agent_platform.identity.infrastructure.persistence.models import (
    TeamMembershipModel,
    TeamModel,
    TenantMembershipModel,
    TenantModel,
    UserModel,
)
from agent_platform.infrastructure.persistence.dependencies import get_session
from agent_platform.security.dependencies import CurrentPrincipal, get_jwt_validator

ISSUER = "https://identity.example.com"
AUDIENCE = "agent-platform-api"
SUBJECT = "subject-1"

USER_ID = uuid4()
TENANT_ID = uuid4()
OTHER_TENANT_ID = uuid4()
TEAM_ID = uuid4()
FORGED_TEAM_ID = uuid4()


def build_app(validator: JwtValidator, session: AsyncSession) -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/whoami")
    async def whoami(principal: CurrentPrincipal) -> dict[str, object]:
        return {
            "user_id": str(principal.user_id),
            "tenant_id": str(principal.tenant_id),
            "issuer": principal.issuer,
            "subject": principal.subject,
            "roles": sorted(principal.roles),
            "team_ids": sorted(str(team_id) for team_id in principal.team_ids),
        }

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        yield session

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_jwt_validator] = lambda: validator
    return app


@pytest.fixture
def signing_keys(
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[rsa.RSAPrivateKey, JwtValidator]:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setattr(
        PyJWKClient,
        "get_signing_key_from_jwt",
        lambda self, token: SimpleNamespace(key=private_key.public_key()),
    )

    validator = JwtValidator(
        TokenSettings(
            issuer=ISSUER,
            audience=AUDIENCE,
            jwks_url="https://identity.example.com/.well-known/jwks.json",
            algorithms=("RS256",),
        )
    )
    return private_key, validator


def make_token(
    private_key: rsa.RSAPrivateKey,
    *,
    subject: str = SUBJECT,
    expired: bool = False,
    extra_claims: dict[str, object] | None = None,
) -> str:
    now = datetime.now(UTC)
    claims: dict[str, object] = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "sub": subject,
        "iat": now - timedelta(minutes=5),
        "exp": now - timedelta(minutes=1) if expired else now + timedelta(minutes=5),
    }
    if extra_claims:
        claims.update(extra_claims)
    return jwt.encode(claims, private_key, algorithm="RS256", headers={"kid": "test-key"})


async def seed_active_membership(session: AsyncSession) -> None:
    session.add(
        UserModel(
            id=USER_ID,
            issuer=ISSUER,
            external_subject=SUBJECT,
            email="user@example.com",
            is_active=True,
        )
    )
    session.add(
        TenantModel(
            id=TENANT_ID,
            name="Example Tenant",
            slug="example-tenant",
            is_active=True,
        )
    )
    session.add(
        TenantMembershipModel(
            id=uuid4(),
            tenant_id=TENANT_ID,
            user_id=USER_ID,
            role="viewer",
            status="active",
        )
    )
    session.add(
        TeamModel(
            id=TEAM_ID,
            tenant_id=TENANT_ID,
            name="Example Team",
            slug="example-team",
            is_active=True,
        )
    )
    session.add(
        TeamMembershipModel(
            id=uuid4(),
            tenant_id=TENANT_ID,
            team_id=TEAM_ID,
            user_id=USER_ID,
        )
    )
    await session.commit()


@pytest.fixture
async def client(
    db_session: AsyncSession,
    signing_keys: tuple[rsa.RSAPrivateKey, JwtValidator],
) -> TestClient:
    _private_key, validator = signing_keys
    await seed_active_membership(db_session)
    return TestClient(build_app(validator, db_session))


def test_missing_bearer_token_returns_401(client: TestClient) -> None:
    response = client.get("/whoami", headers={"X-Tenant-ID": str(TENANT_ID)})

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


def test_invalid_jwt_returns_401(
    client: TestClient,
    signing_keys: tuple[rsa.RSAPrivateKey, JwtValidator],
) -> None:
    private_key, _validator = signing_keys
    token = make_token(private_key, extra_claims={"iss": "https://wrong-issuer.example.com"})

    response = client.get(
        "/whoami",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": str(TENANT_ID),
        },
    )

    assert response.status_code == 401


def test_expired_jwt_returns_401(
    client: TestClient,
    signing_keys: tuple[rsa.RSAPrivateKey, JwtValidator],
) -> None:
    private_key, _validator = signing_keys
    token = make_token(private_key, expired=True)

    response = client.get(
        "/whoami",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": str(TENANT_ID),
        },
    )

    assert response.status_code == 401


def test_missing_tenant_header_returns_400(
    client: TestClient,
    signing_keys: tuple[rsa.RSAPrivateKey, JwtValidator],
) -> None:
    private_key, _validator = signing_keys
    token = make_token(private_key)

    response = client.get(
        "/whoami",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_malformed_tenant_uuid_returns_400(
    client: TestClient,
    signing_keys: tuple[rsa.RSAPrivateKey, JwtValidator],
) -> None:
    private_key, _validator = signing_keys
    token = make_token(private_key)

    response = client.get(
        "/whoami",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": "not-a-uuid",
        },
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_valid_jwt_without_active_tenant_membership_returns_403(
    client: TestClient,
    signing_keys: tuple[rsa.RSAPrivateKey, JwtValidator],
) -> None:
    private_key, _validator = signing_keys
    token = make_token(private_key)

    response = client.get(
        "/whoami",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": str(OTHER_TENANT_ID),
        },
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_forged_role_and_team_claims_do_not_affect_principal(
    client: TestClient,
    signing_keys: tuple[rsa.RSAPrivateKey, JwtValidator],
) -> None:
    private_key, _validator = signing_keys
    token = make_token(
        private_key,
        extra_claims={
            "roles": ["tenant_admin", "platform_admin"],
            "team_ids": [str(FORGED_TEAM_ID)],
            "tenant_id": str(OTHER_TENANT_ID),
        },
    )

    response = client.get(
        "/whoami",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": str(TENANT_ID),
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["roles"] == ["viewer"]
    assert body["team_ids"] == [str(TEAM_ID)]
    assert body["tenant_id"] == str(TENANT_ID)
    assert body["user_id"] == str(USER_ID)


def test_valid_jwt_returns_200_with_db_derived_claims(
    client: TestClient,
    signing_keys: tuple[rsa.RSAPrivateKey, JwtValidator],
) -> None:
    private_key, _validator = signing_keys
    token = make_token(private_key)

    response = client.get(
        "/whoami",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": str(TENANT_ID),
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "user_id": str(USER_ID),
        "tenant_id": str(TENANT_ID),
        "issuer": ISSUER,
        "subject": SUBJECT,
        "roles": ["viewer"],
        "team_ids": [str(TEAM_ID)],
    }
