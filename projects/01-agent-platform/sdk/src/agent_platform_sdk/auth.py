from collections.abc import Awaitable, Callable
from typing import Protocol


class TokenProvider(Protocol):
    async def get_token(self) -> str:
        """Return a valid access token."""


class StaticTokenProvider:
    """Useful for local development and tests."""

    def __init__(self, token: str) -> None:
        if not token.strip():
            raise ValueError("Access token cannot be empty")
        self._token = token

    async def get_token(self) -> str:
        return self._token


class CallableTokenProvider:
    """Integrate with an IDE or external OIDC authentication flow."""

    def __init__(
        self,
        callback: Callable[[], Awaitable[str]],
    ) -> None:
        self._callback = callback

    async def get_token(self) -> str:
        token = await self._callback()
        if not token.strip():
            raise ValueError("Token provider returned an empty token")
        return token
