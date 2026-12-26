from typing import Any

import httpx

from agent_platform_sdk.auth import TokenProvider
from agent_platform_sdk.config import AgentPlatformConfig
from agent_platform_sdk.exceptions import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    RateLimitError,
    ResourceNotFoundError,
    ServerError,
    TransportError,
    ValidationError,
)


class HttpTransport:
    def __init__(
        self,
        config: AgentPlatformConfig,
        token_provider: TokenProvider,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._config = config
        self._token_provider = token_provider
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(
            base_url=config.normalized_base_url,
            timeout=config.timeout_seconds,
            follow_redirects=False,
        )

    async def request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        forbidden = {"authorization", "x-tenant-id"}
        request_headers = dict(headers or {})

        if forbidden.intersection(key.lower() for key in request_headers):
            raise ValueError("Authentication and tenant headers cannot be overridden")

        token = await self._token_provider.get_token()
        request_headers["Authorization"] = f"Bearer {token}"
        request_headers["X-Tenant-ID"] = str(self._config.tenant_id)
        request_headers["Accept"] = "application/json"

        try:
            response = await self._client.request(
                method,
                path,
                json=json,
                headers=request_headers,
            )
        except httpx.TimeoutException as exc:
            raise TransportError("Agent Platform request timed out") from exc
        except httpx.RequestError as exc:
            raise TransportError("Could not connect to Agent Platform") from exc

        if response.is_success:
            if response.status_code == 204 or not response.content:
                return None
            return response.json()

        error_message = self._safe_error_message(response)

        exception_map = {
            400: ValidationError,
            401: AuthenticationError,
            403: AuthorizationError,
            404: ResourceNotFoundError,
            409: ConflictError,
            422: ValidationError,
            429: RateLimitError,
        }

        if response.status_code in exception_map:
            raise exception_map[response.status_code](error_message)

        if response.status_code >= 500:
            raise ServerError("Agent Platform encountered a server error")

        raise TransportError(f"Unexpected Agent Platform response: HTTP {response.status_code}")

    @staticmethod
    def _safe_error_message(response: httpx.Response) -> str:
        try:
            body = response.json()
        except ValueError:
            return "Agent Platform request failed"

        if isinstance(body, dict):
            detail = body.get("detail")
            if isinstance(detail, str):
                return detail

        return "Agent Platform request failed"

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()
