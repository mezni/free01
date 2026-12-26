from uuid import uuid4

import httpx
import pytest

from agent_platform_sdk import (
    AgentPlatformClient,
    AgentPlatformConfig,
    StaticTokenProvider,
)


@pytest.mark.asyncio
async def test_client_sends_authentication_and_tenant_headers():
    tenant_id = uuid4()
    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["authorization"] = request.headers["Authorization"]
        observed["tenant_id"] = request.headers["X-Tenant-ID"]
        return httpx.Response(
            201,
            json={
                "id": str(uuid4()),
                "name": "billing-assistant",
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
        await client.agents.register(name="billing-assistant")

        assert observed["authorization"] == "Bearer test-token"
        assert observed["tenant_id"] == str(tenant_id)
    finally:
        await client.close()
