from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.agents.domain.enums import AccessLevel, AgentStatus
from agent_platform.agents.infrastructure.persistence.access_models import (
    AgentAccessGrantModel,
)
from agent_platform.agents.infrastructure.persistence.models import AgentModel
from agent_platform.core.errors import ForbiddenError, ResourceNotFoundError
from agent_platform.security.principal import Principal

_PERMISSION_RANK = {
    AccessLevel.VIEW: 1,
    AccessLevel.EXECUTE: 2,
    AccessLevel.MANAGE: 3,
}


class AgentAccessService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def require_access(
        self,
        *,
        principal: Principal,
        agent_id: UUID,
        required: AccessLevel,
    ) -> AgentModel:
        result = await self.session.execute(
            select(AgentModel).where(
                AgentModel.id == agent_id,
                AgentModel.tenant_id == principal.tenant_id,
            )
        )
        agent = result.scalar_one_or_none()

        if agent is None:
            raise ResourceNotFoundError("Agent not found")

        if agent.status == AgentStatus.ARCHIVED.value:
            if required == AccessLevel.EXECUTE:
                raise ForbiddenError("Archived agents cannot be executed")

        # Tenant administrator and owner have management access.
        if "tenant_admin" in principal.roles or agent.owner_user_id == principal.user_id:
            return agent

        grant_conditions = [
            AgentAccessGrantModel.user_id == principal.user_id,
        ]

        if principal.team_ids:
            grant_conditions.append(AgentAccessGrantModel.team_id.in_(principal.team_ids))

        grants_result = await self.session.execute(
            select(AgentAccessGrantModel.access_level).where(
                AgentAccessGrantModel.tenant_id == principal.tenant_id,
                AgentAccessGrantModel.agent_id == agent_id,
                # Either a direct user grant or a grant to one of the user's teams.
                or_(*grant_conditions),
            )
        )

        levels = [AccessLevel(value) for value in grants_result.scalars().all()]

        effective_rank = max(
            (_PERMISSION_RANK[level] for level in levels),
            default=0,
        )

        if effective_rank < _PERMISSION_RANK[required]:
            raise ForbiddenError("Agent access denied")

        return agent

    async def grant_access(
        self,
        *,
        principal: Principal,
        agent_id: UUID,
        access_level: AccessLevel,
        user_id: UUID | None = None,
        team_id: UUID | None = None,
    ) -> AgentAccessGrantModel:
        if (user_id is None) == (team_id is None):
            raise ValueError("Exactly one grant subject is required")

        agent = await self.require_access(
            principal=principal,
            agent_id=agent_id,
            required=AccessLevel.MANAGE,
        )

        # Validate that the grantee belongs to this tenant and is active.
        if user_id is not None:
            from agent_platform.identity.infrastructure.persistence.models import (
                TenantMembershipModel,
                UserModel,
            )

            result = await self.session.execute(
                select(TenantMembershipModel)
                .join(UserModel, UserModel.id == TenantMembershipModel.user_id)
                .where(
                    TenantMembershipModel.tenant_id == principal.tenant_id,
                    TenantMembershipModel.user_id == user_id,
                    TenantMembershipModel.status == "active",
                    UserModel.is_active.is_(True),
                )
            )
            if result.scalar_one_or_none() is None:
                raise ResourceNotFoundError("Active tenant user not found")

        if team_id is not None:
            from agent_platform.identity.infrastructure.persistence.models import (
                TeamModel,
            )

            result = await self.session.execute(
                select(TeamModel).where(
                    TeamModel.id == team_id,
                    TeamModel.tenant_id == principal.tenant_id,
                    TeamModel.is_active.is_(True),
                )
            )
            if result.scalar_one_or_none() is None:
                raise ResourceNotFoundError("Active tenant team not found")

        # A grant cannot target the agent owner: the owner already has
        # management access through ownership.
        if user_id == agent.owner_user_id:
            raise ValueError("The agent owner already has management access")

        conditions = (
            AgentAccessGrantModel.user_id == user_id
            if user_id is not None
            else AgentAccessGrantModel.team_id == team_id
        )

        result = await self.session.execute(
            select(AgentAccessGrantModel).where(
                AgentAccessGrantModel.tenant_id == principal.tenant_id,
                AgentAccessGrantModel.agent_id == agent_id,
                conditions,
            )
        )
        existing = result.scalar_one_or_none()

        if existing is not None:
            existing.access_level = access_level.value
            existing.granted_by = principal.user_id
            return existing

        grant = AgentAccessGrantModel(
            tenant_id=principal.tenant_id,
            agent_id=agent_id,
            user_id=user_id,
            team_id=team_id,
            access_level=access_level.value,
            granted_by=principal.user_id,
        )
        self.session.add(grant)
        try:
            await self.session.flush()
        except IntegrityError as err:
            raise ValueError("Conflict: duplicate access grant") from err
        return grant

    async def revoke_access(
        self,
        *,
        principal: Principal,
        agent_id: UUID,
        grant_id: UUID,
    ) -> None:
        await self.require_access(
            principal=principal,
            agent_id=agent_id,
            required=AccessLevel.MANAGE,
        )

        result = await self.session.execute(
            select(AgentAccessGrantModel).where(
                AgentAccessGrantModel.id == grant_id,
                AgentAccessGrantModel.tenant_id == principal.tenant_id,
                AgentAccessGrantModel.agent_id == agent_id,
            )
        )
        grant = result.scalar_one_or_none()

        if grant is None:
            raise ResourceNotFoundError("Access grant not found")

        await self.session.delete(grant)
        await self.session.flush()
