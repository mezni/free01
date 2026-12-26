from datetime import UTC, datetime

from agent_platform.agents.application.ports import (
    AgentRepository,
    AgentVersionRepository,
)
from agent_platform.agents.domain.enums import AgentStatus, VersionStatus
from agent_platform.core.errors import ConflictError, ResourceNotFoundError


class PublishAgentHandler:
    def __init__(
        self,
        agents: AgentRepository,
        versions: AgentVersionRepository,
    ) -> None:
        self.agents = agents
        self.versions = versions

    async def execute(
        self,
        *,
        tenant_id,
        agent_id,
        version_id,
    ) -> None:
        agent = await self.agents.get_by_id(
            tenant_id=tenant_id,
            agent_id=agent_id,
        )
        if agent is None:
            raise ResourceNotFoundError("Agent not found")

        if agent.status == AgentStatus.ARCHIVED:
            raise ConflictError("Archived agents cannot be published")

        version = await self.versions.get_by_id(
            tenant_id=tenant_id,
            agent_id=agent_id,
            version_id=version_id,
        )
        if version is None:
            raise ResourceNotFoundError("Agent version not found")

        if version.status != VersionStatus.DRAFT:
            raise ConflictError("Only draft versions can be published")

        version.publish(datetime.now(UTC))
        agent.publish(version.id)

        await self.versions.save(version)
        await self.agents.save(agent)
