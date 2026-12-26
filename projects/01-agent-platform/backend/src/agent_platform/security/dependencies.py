from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from starlette.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.core.errors import AuthenticationError, ValidationError
from agent_platform.identity.application.membership_service import MembershipService
from agent_platform.identity.infrastructure.jwt_validator import (
    InvalidTokenError,
    JwtValidator,
)
from agent_platform.infrastructure.persistence.dependencies import get_session
from agent_platform.security.principal import Principal

bearer_scheme = HTTPBearer(auto_error=False)


def get_jwt_validator(request: Request) -> JwtValidator:
    return request.app.state.jwt_validator


async def get_current_principal(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    session: Annotated[AsyncSession, Depends(get_session)],
    jwt_validator: Annotated[JwtValidator, Depends(get_jwt_validator)],
    tenant_header: Annotated[str | None, Header(alias="X-Tenant-ID")] = None,
) -> Principal:
    if credentials is None:
        raise AuthenticationError("Authentication required")

    if not tenant_header:
        raise ValidationError("X-Tenant-ID header is required")

    try:
        tenant_id = UUID(tenant_header)
    except ValueError as exc:
        raise ValidationError("Invalid X-Tenant-ID") from exc

    # PyJWKClient is synchronous; avoid blocking the async event loop.
    try:
        claims = await run_in_threadpool(
            jwt_validator.validate,
            credentials.credentials,
        )
    except InvalidTokenError as exc:
        raise AuthenticationError("Invalid access token") from exc

    issuer = claims.get("iss")
    subject = claims.get("sub")

    if not isinstance(issuer, str) or not isinstance(subject, str):
        raise AuthenticationError("Invalid token identity")

    return await MembershipService(session).resolve_principal(
        issuer=issuer,
        subject=subject,
        tenant_id=tenant_id,
    )


CurrentPrincipal = Annotated[Principal, Depends(get_current_principal)]
