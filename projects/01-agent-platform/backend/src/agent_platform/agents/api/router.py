from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.agents.api.schemas import (
    AgentResponse,
    CreateAgentVersionRequest,
    PublishAgentRequest,
    RegisterAgentRequest,
)
from agent_platform.agents.application.handlers.create_agent_version import (
    CreateAgentVersionHandler,
)
from agent_platform.agents.application.handlers.publish_agent import (
    PublishAgentHandler,
)
from agent_platform.agents.application.handlers.register_agent import (
    RegisterAgentHandler,
)
from agent_platform.agents.domain.enums import AgentStatus
from agent_platform.agents.infrastructure.persistence.repositories import (
    SqlAlchemyAgentRepository,
    SqlAlchemyAgentVersionRepository,
)
from agent_platform.agents.infrastructure.validation.definition_validator import (
    DefinitionValidator,
)
from agent_platform.infrastructure.persistence.dependencies import get_session
from agent_platform.security.dependencies import CurrentPrincipal
from agent_platform.security.authorization import require_roles

router = APIRouter(prefix="/agents", tags=["agents"])

AdminPrincipal = Annotated[
    object,
    Depends(require_roles("tenant_admin")),
]


@router.post("", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def register_agent(
    payload: RegisterAgentRequest,
    principal: CurrentPrincipal,
    _: AdminPrincipal,
    session: AsyncSession = Depends(get_session),
):
    agents = SqlAlchemyAgentRepository(session)
    handler = RegisterAgentHandler(agents)

    agent = await handler.execute(
        tenant_id=principal.tenant_id,
        owner_user_id=principal.user_id,
        name=payload.name,
        description=payload.description,
    )

    await session.commit()
    return agent


@router.post(
    "/{agent_id}/versions",
    status_code=status.HTTP_201_CREATED,
)
async def create_agent_version(
    agent_id: UUID,
    payload: CreateAgentVersionRequest,
    principal: CurrentPrincipal,
    _: AdminPrincipal,
    session: AsyncSession = Depends(get_session),
):
    agents = SqlAlchemyAgentRepository(session)
    versions = SqlAlchemyAgentVersionRepository(session, principal.tenant_id)

    handler = CreateAgentVersionHandler(
        agents,
        versions,
        DefinitionValidator(),
    )

    version = await handler.execute(
        tenant_id=principal.tenant_id,
        agent_id=agent_id,
        version=payload.version,
        definition=payload.definition,
    )

    await session.commit()
    return {
        "id": version.id,
        "agent_id": version.agent_id,
        "version": version.version,
        "definition_hash": version.definition_hash,
        "status": version.status.value,
    }


@router.post("/{agent_id}/publish")
async def publish_agent(
    agent_id: UUID,
    payload: PublishAgentRequest,
    principal: CurrentPrincipal,
    _: AdminPrincipal,
    session: AsyncSession = Depends(get_session),
):
    agents = SqlAlchemyAgentRepository(session)
    versions = SqlAlchemyAgentVersionRepository(session, principal.tenant_id)

    handler = PublishAgentHandler(agents, versions)
    await handler.execute(
        tenant_id=principal.tenant_id,
        agent_id=agent_id,
        version_id=payload.version_id,
    )

    await session.commit()
    return {"agent_id": agent_id, "status": AgentStatus.PUBLISHED.value}
