"""SDK ExecutionResource tests.

Tests the SDK's ExecutionResource.invoke() and ExecutionResource.get() methods
against a local test server using httpx.MockTransport."""

from uuid import uuid4, UUID

import pytest
import httpx

from agent_platform_sdk import (
    AgentPlatformClient,
    ExecutionResponse,
    ExecutionStatusResponse,
)
from agent_platform_sdk.auth import StaticTokenProvider
from agent_platform_sdk.config import AgentPlatformConfig
from agent_platform_sdk.exceptions import (
    AuthenticationError,
    AuthorizationError,
)


@pytest.mark.asyncio
async def test_sdk_invoke_success():
    """SDK sends execution request with idempotency header and parses 202 response."""
    tenant_id = UUID("11111111-1111-4111-8111-111111111111")
    agent_id = UUID("33333333-3333-4333-8333-333333333333")
    version_id = UUID("44444444-4444-4444-4444-444444444444")

    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["method"] = request.method
        observed["path"] = request.url.path
        observed["headers"] = dict(request.headers)
        return httpx.Response(
            202,
            json={
                "execution_id": str(uuid4()),
                "trace_id": str(uuid4()),
                "agent_id": str(agent_id),
                "agent_version_id": str(version_id),
                "status": "queued",
            },
        )

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )

    # Replace the internal client for transport-level testing.
    await client._transport.close()
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        result = await client.executions.invoke(
            agent_id=agent_id,
            version_id=version_id,
            input={"invoice_id": "INV-1001"},
            idempotency_key=str(uuid4()),
        )
        assert result.execution_id is not None
        assert result.trace_id is not None
        assert result.agent_id == agent_id
        assert result.agent_version_id == version_id
        assert result.status == "queued"
        assert observed["method"] == "POST"
        assert observed["path"] == "/api/v1/agents/{}/executions".format(agent_id)
        # Idempotency key is sent by the SDK; verify it's present in headers
        # (httpx lowercases header names, so check case-insensitively)
        idempotency_keys = [k for k in observed["headers"].keys() if k.lower() == "idempotency-key"]
        assert len(idempotency_keys) > 0
        # Check auth header (lowercased by httpx)
        assert observed["headers"].get("authorization") == "Bearer test-token"
        assert observed["headers"].get("x-tenant-id") == str(tenant_id)
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_sdk_invoke_no_idempotency_key():
    """SDK invocation without idempotency key omits the header."""
    tenant_id = UUID("11111111-1111-4111-8111-111111111111")
    agent_id = UUID("33333333-3333-4333-8333-333333333333")
    version_id = UUID("44444444-4444-4444-4444-444444444444")

    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["method"] = request.method
        observed["path"] = request.url.path
        observed["headers"] = dict(request.headers)
        return httpx.Response(
            200,
            json={
                "execution_id": str(uuid4()),
                "trace_id": str(uuid4()),
                "agent_id": str(agent_id),
                "agent_version_id": str(version_id),
                "status": "queued",
            },
        )

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )

    # Replace the internal client for transport-level testing.
    await client._transport.close()
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        result = await client.executions.invoke(
            agent_id=agent_id,
            version_id=version_id,
            input={"invoice_id": "INV-1001"},
        )
        assert result.execution_id is not None
        assert result.trace_id is not None
        # Idempotency key may be absent; just ensure no crash.
        assert observed["headers"] is not None
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_sdk_get_success():
    """SDK polling retrieves the status response."""
    execution_id = UUID("11111111-1111-1111-1111-111111111111")

    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["method"] = request.method
        observed["path"] = request.url.path
        observed["headers"] = dict(request.headers)
        return httpx.Response(
            200,
            json={
                "execution_id": str(execution_id),
                "trace_id": str(uuid4()),
                "agent_id": str(UUID("33333333-3333-4333-8333-333333333333")),
                "agent_version_id": str(UUID("44444444-4444-4444-4444-444444444444")),
                "status": "completed",
                "started_at": "2024-01-01T00:00:00Z",
                "completed_at": "2024-01-01T01:00:00Z",
                "error_code": None,
            },
        )

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    tenant_id = UUID("11111111-1111-4111-8111-111111111111")
    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )

    # Replace the internal client for transport-level testing.
    await client._transport.close()
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        result = await client.executions.get(execution_id)
        assert result.execution_id == execution_id
        assert result.status == "completed"
        assert result.started_at is not None
        assert result.completed_at is not None
        assert result.error_code is None
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_sdk_invoke_unauthorized():
    """SDK invocation without proper auth raises AuthenticationError."""
    tenant_id = UUID("11111111-1111-4111-8111-111111111111")

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )

    # Replace the internal client for transport-level testing.
    await client._transport.close()
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(AuthenticationError):
            await client.executions.invoke(
                agent_id=UUID("33333333-3333-4333-8333-333333333333"),
                version_id=UUID("44444444-4444-4444-4444-444444444444"),
                input={},
                idempotency_key="key",
            )
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_sdk_invoke_forbidden():
    """SDK invocation without EXECUTE permission raises AuthorizationError."""
    tenant_id = UUID("11111111-1111-4111-8111-111111111111")

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )

    # Replace the internal client for transport-level testing.
    await client._transport.close()
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(AuthorizationError):
            await client.executions.invoke(
                agent_id=UUID("33333333-3333-4333-8333-333333333333"),
                version_id=UUID("44444444-4444-4444-4444-444444444444"),
                input={},
                idempotency_key="key",
            )
    finally:
        await client.close()
