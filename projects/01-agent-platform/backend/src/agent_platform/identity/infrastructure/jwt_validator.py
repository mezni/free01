from dataclasses import dataclass
from typing import Any
from uuid import UUID

import jwt
from jwt import PyJWKClient


@dataclass(frozen=True, slots=True)
class TokenSettings:
    issuer: str
    audience: str
    jwks_url: str
    algorithms: tuple[str, ...] = ("RS256",)


class InvalidTokenError(Exception):
    pass


class JwtValidator:
    def __init__(self, settings: TokenSettings) -> None:
        if not settings.algorithms:
            raise ValueError("At least one JWT algorithm is required")

        if any(algorithm not in {"RS256", "ES256"} for algorithm in settings.algorithms):
            raise ValueError("Only asymmetric JWT algorithms are allowed")

        self.settings = settings
        self.jwks_client = PyJWKClient(
            settings.jwks_url,
            cache_jwk_set=True,
            lifespan=300,
        )

    def validate(self, token: str) -> dict[str, Any]:
        try:
            signing_key = self.jwks_client.get_signing_key_from_jwt(token)

            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=list(self.settings.algorithms),
                issuer=self.settings.issuer,
                audience=self.settings.audience,
                options={
                    "require": ["exp", "iat", "sub", "iss", "aud"],
                },
                leeway=30,
            )

            if not isinstance(payload.get("sub"), str):
                raise InvalidTokenError("Invalid subject")

            return payload

        except (
            jwt.PyJWTError,
            ValueError,
            TypeError,
        ) as exc:
            raise InvalidTokenError("Invalid access token") from exc
