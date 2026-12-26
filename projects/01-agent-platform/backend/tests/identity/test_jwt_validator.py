from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt import PyJWKClient

from agent_platform.identity.infrastructure.jwt_validator import (
    InvalidTokenError,
    JwtValidator,
    TokenSettings,
)


def test_jwt_validator_rejects_empty_algorithms() -> None:
    with pytest.raises(ValueError):
        TokenSettings(
            issuer="https://identity.example.com",
            audience="agent-platform-api",
            jwks_url="https://identity.example.com/.well-known/jwks.json",
            algorithms=(),
        )
        JwtValidator(
            TokenSettings(
                issuer="https://identity.example.com",
                audience="agent-platform-api",
                jwks_url="https://identity.example.com/.well-known/jwks.json",
                algorithms=(),
            )
        )


def test_jwt_validator_rejects_symmetric_algorithm() -> None:
    with pytest.raises(ValueError):
        JwtValidator(
            TokenSettings(
                issuer="https://identity.example.com",
                audience="agent-platform-api",
                jwks_url="https://identity.example.com/.well-known/jwks.json",
                algorithms=("HS256",),
            )
        )
