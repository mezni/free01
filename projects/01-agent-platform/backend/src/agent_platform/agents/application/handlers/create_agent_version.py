from uuid import uuid4

from agent_platform.agents.application.ports import (
    AgentRepository,
    AgentVersionRepository,
)
from agent_platform.agents.domain.agent_version import AgentVersion
from agent_platform.agents.domain.enums import AgentStatus
from agent_platform.agents.infrastructure.validation.definition_validator import (
    DefinitionValidator,
    validate_version,
)
from agent_platform.core.errors import ConflictError, ResourceNotFoundError


class CreateAgentVersionHandler:
    def __init__(
        self,
        agents: AgentRepository,
        versions: AgentVersionRepository,
        validator: DefinitionValidator,
    ) -> None:
        self.agents = agents
        self.versions = versions
        self.validator = validator

    async def execute(
        self,
        *,
        tenant_id,
        agent_id,
        version: str,
        definition: dict,
    ) -> AgentVersion:
        agent = await self.agents.get_by_id(
            tenant_id=tenant_id,
            agent_id=agent_id,
        )
        if agent is None:
            raise ResourceNotFoundError("Agent not found")

        if agent.status == AgentStatus.ARCHIVED:
            raise ConflictError("Cannot create a version for an archived agent")

        validate_version(version)
        self.validator.validate(definition)

        existing = await self.versions.get_by_number(
            tenant_id=tenant_id,
            agent_id=agent_id,
            version=version,
        )
        if existing:
            raise ConflictError("This agent version already exists")

        agent_version = AgentVersion(
            id=uuid4(),
            agent_id=agent_id,
            version=version,
            definition=definition,
            definition_hash=self.validator.fingerprint(definition),
        )
        await self.versions.add(agent_version)
        return agent_version
