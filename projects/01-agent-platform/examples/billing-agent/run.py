"""Submit a billing execution once the execution API/worker are available."""

import asyncio
import json
import os
from uuid import UUID

from agent_platform_sdk import AgentPlatformClient, AgentPlatformConfig, StaticTokenProvider


async def main() -> None:
    token = os.environ["AGENT_PLATFORM_TOKEN"]
    tenant_id = UUID(os.environ["AGENT_PLATFORM_TENANT_ID"])
    agent_id = UUID(os.environ["AGENT_PLATFORM_AGENT_ID"])
    version_id = UUID(os.environ["AGENT_PLATFORM_VERSION_ID"])

    config = AgentPlatformConfig(
        base_url=os.getenv("AGENT_PLATFORM_URL", "http://localhost:8000"),
        tenant_id=tenant_id,
    )

    async with AgentPlatformClient(config, StaticTokenProvider(token)) as client:
        execution = await client.executions.invoke(
            agent_id=agent_id,
            version_id=version_id,
            input={"invoice_id": "INV-1001"},
            idempotency_key="billing-demo-inv-1001",
        )
        print(json.dumps(execution.model_dump(mode="json"), indent=2))


if __name__ == "__main__":
    asyncio.run(main())
