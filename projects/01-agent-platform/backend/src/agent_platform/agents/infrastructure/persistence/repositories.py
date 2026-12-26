from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.agents.application.ports import (
    AgentRepository,
    AgentVersionRepository,
)
from agent_platform.agents.domain.agent import Agent
from agent_platform.agents.domain.agent_version import AgentVersion
from agent_platform.agents.domain.enums import AgentStatus, VersionStatus
from agent_platform.agents.infrastructure.persistence.models import (
    AgentModel,
    AgentVersionModel,
)


class SqlAlchemyAgentRepository(AgentRepository):
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self.session = session
        self.tenant_id = tenant_id

    async def add(self, agent: Agent) -> None:
        self.session.add(
            AgentModel(
                id=agent.id,
                tenant_id=agent.tenant_id,
                owner_user_id=agent.owner_user_id,
                name=agent.name,
                slug=agent.slug,
                description=agent.description,
                status=agent.status.value,
                published_version_id=agent.published_version_id,
            )
        )

    async def get_by_id(self, *, tenant_id: UUID, agent_id: UUID) -> Agent | None:
        result = await self.session.execute(
            select(AgentModel).where(
                AgentModel.id == agent_id,
                AgentModel.tenant_id == tenant_id,
            )
        )
        row = result.scalar_one_or_none()
        if row is None:
            return None

        return Agent(
            id=row.id,
            tenant_id=row.tenant_id,
            owner_user_id=row.owner_user_id,
            name=row.name,
            slug=row.slug,
            description=row.description,
            status=AgentStatus(row.status),
            published_version_id=row.published_version_id,
        )

    async def get_by_slug(self, *, tenant_id: UUID, slug: str) -> Agent | None:
        result = await self.session.execute(
            select(AgentModel).where(
                AgentModel.tenant_id == tenant_id,
                AgentModel.slug == slug,
            )
        )
        row = result.scalar_one_or_none()
        if row is None:
            return None

        return Agent(
            id=row.id,
            tenant_id=row.tenant_id,
            owner_user_id=row.owner_user_id,
            name=row.name,
            slug=row.slug,
            description=row.description,
            status=AgentStatus(row.status),
            published_version_id=row.published_version_id,
        )

    async def save(self, agent: Agent) -> None:
        row = await self.session.get(AgentModel, agent.id)
        if row is None or row.tenant_id != self.tenant_id:
            raise ValueError("Agent not found in tenant")
        row.name = agent.name
        row.description = agent.description
        row.status = agent.status.value
        row.published_version_id = agent.published_version_id


class SqlAlchemyAgentVersionRepository(AgentVersionRepository):
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self.session = session
        self.tenant_id = tenant_id

    async def add(self, version: AgentVersion) -> None:
        # New versions only. Published versions must never be updated.
        self.session.add(
            AgentVersionModel(
                id=version.id,
                tenant_id=self.tenant_id,
                agent_id=version.agent_id,
                version=version.version,
                definition=version.definition,
                definition_hash=version.definition_hash,
                status=version.status.value,
                published_at=version.published_at,
            )
        )

    async def get_by_id(
        self, *, tenant_id: UUID, agent_id: UUID, version_id: UUID
    ) -> AgentVersion | None:
        result = await self.session.execute(
            select(AgentVersionModel).where(
                AgentVersionModel.tenant_id == tenant_id,
                AgentVersionModel.agent_id == agent_id,
                AgentVersionModel.id == version_id,
            )
        )
        row = result.scalar_one_or_none()
        return self._to_domain(row) if row else None

    async def get_by_number(
        self, *, tenant_id: UUID, agent_id: UUID, version: str
    ) -> AgentVersion | None:
        result = await self.session.execute(
            select(AgentVersionModel).where(
                AgentVersionModel.tenant_id == tenant_id,
                AgentVersionModel.agent_id == agent_id,
                AgentVersionModel.version == version,
            )
        )
        row = result.scalar_one_or_none()
        return self._to_domain(row) if row else None

    async def list_for_agent(self, *, tenant_id: UUID, agent_id: UUID) -> list[AgentVersion]:
        result = await self.session.execute(
            select(AgentVersionModel)
            .where(
                AgentVersionModel.tenant_id == tenant_id,
                AgentVersionModel.agent_id == agent_id,
            )
            .order_by(AgentVersionModel.created_at.desc())
        )
        return [self._to_domain(row) for row in result.scalars().all()]

    async def save(self, version: AgentVersion) -> None:
        row = await self.session.get(AgentVersionModel, version.id)
        if row is None or row.tenant_id != self.tenant_id:
            raise ValueError("Agent version not found in tenant")
        if row.status in {
            VersionStatus.PUBLISHED.value,
            VersionStatus.DEPRECATED.value,
        }:
            raise ValueError("Published agent versions are immutable")
        row.status = version.status.value
        row.published_at = version.published_at

    @staticmethod
    def _to_domain(row: AgentVersionModel) -> AgentVersion:
        return AgentVersion(
            id=row.id,
            agent_id=row.agent_id,
            version=row.version,
            definition=row.definition,
            definition_hash=row.definition_hash,
            status=VersionStatus(row.status),
            published_at=row.published_at,
        )
