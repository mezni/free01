from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.core.errors import ForbiddenError
from agent_platform.identity.infrastructure.persistence.models import (
    TeamMembershipModel,
    TeamModel,
    TenantMembershipModel,
    TenantModel,
    UserModel,
)
from agent_platform.security.principal import Principal


class MembershipService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def resolve_principal(
        self,
        *,
        issuer: str,
        subject: str,
        tenant_id: UUID,
    ) -> Principal:
        statement = (
            select(UserModel, TenantMembershipModel, TenantModel)
            .join(
                TenantMembershipModel,
                TenantMembershipModel.user_id == UserModel.id,
            )
            .join(
                TenantModel,
                TenantModel.id == TenantMembershipModel.tenant_id,
            )
            .where(
                UserModel.issuer == issuer,
                UserModel.external_subject == subject,
                UserModel.is_active.is_(True),
                TenantMembershipModel.tenant_id == tenant_id,
                TenantMembershipModel.status == "active",
                TenantModel.is_active.is_(True),
            )
        )

        result = await self._session.execute(statement)
        row = result.one_or_none()

        if row is None:
            # Avoid revealing whether the user, tenant, or membership exists.
            raise ForbiddenError("Active tenant membership required")

        user, membership, _tenant = row

        team_statement = (
            select(TeamMembershipModel.team_id)
            .join(
                TeamModel,
                (TeamModel.id == TeamMembershipModel.team_id)
                & (TeamModel.tenant_id == TeamMembershipModel.tenant_id),
            )
            .where(
                TeamMembershipModel.tenant_id == tenant_id,
                TeamMembershipModel.user_id == user.id,
                TeamModel.is_active.is_(True),
            )
        )

        team_result = await self._session.execute(team_statement)
        team_ids = frozenset(team_result.scalars().all())

        return Principal(
            user_id=user.id,
            tenant_id=tenant_id,
            issuer=issuer,
            subject=subject,
            email=user.email,
            roles=frozenset({membership.role}),
            team_ids=team_ids,
        )
