from typing import Protocol
from uuid import UUID

from agent_platform.agents.domain.agent import Agent
from agent_platform.agents.domain.agent_version import AgentVersion


class AgentRepository(Protocol):
    async def add(self, agent: Agent) -> None: ...

    async def get_by_id(self, *, tenant_id: UUID, agent_id: UUID) -> Agent | None: ...

    async def get_by_slug(self, *, tenant_id: UUID, slug: str) -> Agent | None: ...

    async def save(self, agent: Agent) -> None: ...


class AgentVersionRepository(Protocol):
    async def add(self, version: AgentVersion) -> None: ...

    async def get_by_id(
        self, *, tenant_id: UUID, agent_id: UUID, version_id: UUID
    ) -> AgentVersion | None: ...

    async def get_by_number(
        self, *, tenant_id: UUID, agent_id: UUID, version: str
    ) -> AgentVersion | None: ...

    async def list_for_agent(self, *, tenant_id: UUID, agent_id: UUID) -> list[AgentVersion]: ...

    async def save(self, version: AgentVersion) -> None: ...
