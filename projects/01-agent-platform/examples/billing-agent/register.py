"""Register and publish the billing-agent definition through the SDK.

Requires an OIDC access token and a tenant membership already provisioned in
Agent Platform. The runtime/tool implementation is not yet wired end to end.
"""

import asyncio
import os
from uuid import UUID

from agent import create_agent
from agent_platform_sdk import (
    AgentPlatformClient,
    AgentPlatformConfig,
    StaticTokenProvider,
)


async def main() -> None:
    token = os.environ["AGENT_PLATFORM_TOKEN"]
    tenant_id = UUID(os.environ["AGENT_PLATFORM_TENANT_ID"])
    definition = create_agent()

    config = AgentPlatformConfig(
        base_url=os.getenv("AGENT_PLATFORM_URL", "http://localhost:8000"),
        tenant_id=tenant_id,
    )

    async with AgentPlatformClient(config, StaticTokenProvider(token)) as client:
        agent = await client.agents.register(
            name=definition.agent.name,
            description=definition.agent.description,
        )
        version = await client.agents.create_version(
            agent_id=UUID(agent["id"]),
            version="1.0.0",
            definition=definition,
        )
        await client.agents.publish(
            agent_id=UUID(agent["id"]),
            version_id=UUID(version["id"]),
        )
        print(f"Agent ID: {agent['id']}")
        print(f"Published version ID: {version['id']}")


if __name__ == "__main__":
    asyncio.run(main())
