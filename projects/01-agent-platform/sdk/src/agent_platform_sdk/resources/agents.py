from typing import Any
from uuid import UUID

from agent_platform_sdk.definitions.models import AgentDefinition
from agent_platform_sdk.transport.http import HttpTransport


class AgentResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    async def register(
        self,
        *,
        name: str,
        description: str = "",
    ) -> dict[str, Any]:
        return await self._transport.request(
            "POST",
            "/api/v1/agents",
            json={
                "name": name,
                "description": description,
            },
        )

    async def create_version(
        self,
        *,
        agent_id: UUID,
        version: str,
        definition: AgentDefinition,
    ) -> dict[str, Any]:
        return await self._transport.request(
            "POST",
            f"/api/v1/agents/{agent_id}/versions",
            json={
                "version": version,
                "definition": definition.to_platform_payload(),
            },
        )

    async def publish(
        self,
        *,
        agent_id: UUID,
        version_id: UUID,
    ) -> dict[str, Any]:
        return await self._transport.request(
            "POST",
            f"/api/v1/agents/{agent_id}/publish",
            json={"version_id": str(version_id)},
        )
