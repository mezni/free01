from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.agents.api.access_schemas import (
    AgentAccessGrantResponse,
    GrantAgentAccessRequest,
)
from agent_platform.agents.application.access_service import AgentAccessService
from agent_platform.agents.domain.enums import AccessLevel
from agent_platform.agents.infrastructure.persistence.access_models import (
    AgentAccessGrantModel,
)
from agent_platform.infrastructure.persistence.dependencies import get_session
from agent_platform.security.dependencies import CurrentPrincipal

router = APIRouter(prefix="/agents/{agent_id}/access", tags=["agent-access"])


@router.post(
    "",
    response_model=AgentAccessGrantResponse,
    status_code=status.HTTP_201_CREATED,
)
async def grant_agent_access(
    agent_id: UUID,
    payload: GrantAgentAccessRequest,
    principal: CurrentPrincipal,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    service = AgentAccessService(session)

    grant = await service.grant_access(
        principal=principal,
        agent_id=agent_id,
        user_id=payload.user_id,
        team_id=payload.team_id,
        access_level=payload.access_level,
    )

    await session.commit()
    return grant


@router.get("", response_model=list[AgentAccessGrantResponse])
async def list_agent_access(
    agent_id: UUID,
    principal: CurrentPrincipal,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    service = AgentAccessService(session)

    await service.require_access(
        principal=principal,
        agent_id=agent_id,
        required=AccessLevel.MANAGE,
    )

    result = await session.execute(
        select(AgentAccessGrantModel)
        .where(
            AgentAccessGrantModel.tenant_id == principal.tenant_id,
            AgentAccessGrantModel.agent_id == agent_id,
        )
        .order_by(AgentAccessGrantModel.created_at.asc())
    )
    return list(result.scalars().all())


@router.delete(
    "/{grant_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def revoke_agent_access(
    agent_id: UUID,
    grant_id: UUID,
    principal: CurrentPrincipal,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    service = AgentAccessService(session)

    await service.revoke_access(
        principal=principal,
        agent_id=agent_id,
        grant_id=grant_id,
    )

    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
