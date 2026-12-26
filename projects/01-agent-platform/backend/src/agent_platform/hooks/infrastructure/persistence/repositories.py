from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.hooks.domain.errors import HookAuthorizationError
from agent_platform.hooks.infrastructure.persistence.models import (
    HookCatalogModel,
    AgentHookBindingsModel,
)


class HookCatalogRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_active(self, identifier: str, version: str) -> HookCatalogModel | None:
        """Get an active hook definition from the catalog."""
        stmt = select(HookCatalogModel).where(
            HookCatalogModel.identifier == identifier,
            HookCatalogModel.version == version,
            HookCatalogModel.status == "active",
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_point(self, hook_point: str) -> list[HookCatalogModel]:
        """List all active hook definitions for a given lifecycle point."""
        stmt = select(HookCatalogModel).where(
            HookCatalogModel.hook_point == hook_point,
            HookCatalogModel.status == "active",
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())


class AgentHookBindingsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_bindings(
        self,
        *,
        tenant_id,
        agent_id,
        agent_version_id,
        hook_point,
    ) -> list:
        """Get hook bindings for a given agent version and lifecycle point."""
        stmt = (
            select(AgentHookBindingsModel)
            .where(
                AgentHookBindingsModel.tenant_id == tenant_id,
                AgentHookBindingsModel.agent_id == agent_id,
                AgentHookBindingsModel.agent_version_id == agent_version_id,
                AgentHookBindingsModel.hook_point == hook_point,
                AgentHookBindingsModel.enabled.is_(True),
            )
            .order_by(
                AgentHookBindingsModel.execution_order.asc(),
                AgentHookBindingsModel.id.asc(),
            )
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def create_binding(self, binding) -> None:
        """Create a new hook binding (called within a transaction)."""
        self._session.add(binding)

    async def update_binding(self, binding) -> None:
        """Update an existing binding (called within a transaction for publication)."""
        pass  # SQLAlchemy tracks changes automatically
