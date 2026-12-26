from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from agent_platform.agents.application.access_service import AgentAccessService
from agent_platform.agents.infrastructure.persistence.repositories import (
    SqlAlchemyAgentRepository,
    SqlAlchemyAgentVersionRepository,
)
from agent_platform.core.errors import (
    AuthorizationError,
    ConflictError,
    ForbiddenError,
    ResourceNotFoundError,
    ValidationError,
)
from agent_platform.executions.api.schemas import (
    ExecutionResponse,
    ExecutionStatusResponse,
    SubmitExecutionRequest,
)
from agent_platform.executions.application.handlers.get_execution import GetExecutionHandler
from agent_platform.executions.application.handlers.submit_execution import SubmitExecutionHandler
from agent_platform.executions.infrastructure.persistence.repositories import (
    ExecutionRepository,
    OutboxRepository,
)
from agent_platform.infrastructure.persistence.dependencies import get_session
from agent_platform.security.dependencies import CurrentPrincipal
from agent_platform.security.principal import Principal

router = APIRouter(prefix="/api/v1", tags=["executions"])


async def get_submit_handler(
    principal: CurrentPrincipal,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> SubmitExecutionHandler:
    return SubmitExecutionHandler(
        execution_repo=ExecutionRepository(session),
        outbox_repo=OutboxRepository(session),
        agent_access_service=AgentAccessService(session),
        agent_repo=SqlAlchemyAgentRepository(session, principal.tenant_id),
        version_repo=SqlAlchemyAgentVersionRepository(session, principal.tenant_id),
    )


async def get_execution_handler(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> GetExecutionHandler:
    return GetExecutionHandler(
        execution_repo=ExecutionRepository(session),
        agent_access_service=AgentAccessService(session),
    )


@router.post(
    "/agents/{agent_id}/executions",
    response_model=ExecutionResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def submit_execution(
    agent_id: UUID,
    payload: SubmitExecutionRequest,
    principal: CurrentPrincipal,
    session: Annotated[AsyncSession, Depends(get_session)],
    handler: Annotated[SubmitExecutionHandler, Depends(get_submit_handler)],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> ExecutionResponse:
    try:
        execution = await handler.handle(
            agent_id=agent_id,
            version_id=payload.version_id,
            input_payload=payload.input,
            idempotency_key=idempotency_key,
            principal=principal,
        )
        await session.commit()
        return ExecutionResponse(
            execution_id=execution.id,
            trace_id=execution.trace_id,
            agent_id=execution.agent_id,
            agent_version_id=execution.agent_version_id,
            status=execution.status.value,
            created_at=execution.created_at,
        )
    except IntegrityError as exc:
        await session.rollback()
        if idempotency_key:
            existing = await ExecutionRepository(session).find_by_idempotency_key(
                tenant_id=principal.tenant_id,
                requested_by=principal.user_id,
                key=idempotency_key,
            )
            if (
                existing is not None
                and existing.request_fingerprint == execution.request_fingerprint
            ):
                return ExecutionResponse(
                    execution_id=existing.id,
                    trace_id=existing.trace_id,
                    agent_id=existing.agent_id,
                    agent_version_id=existing.agent_version_id,
                    status=existing.status.value,
                    created_at=existing.created_at,
                )
        raise HTTPException(status_code=409, detail="Idempotency key conflict") from exc
    except ConflictError as exc:
        await session.rollback()
        raise HTTPException(status_code=409, detail=exc.message) from exc
    except (AuthorizationError, ForbiddenError) as exc:
        await session.rollback()
        raise HTTPException(status_code=403, detail="Execution is not authorized") from exc
    except ResourceNotFoundError as exc:
        await session.rollback()
        raise HTTPException(status_code=404, detail="Agent or version not found") from exc
    except ValidationError as exc:
        await session.rollback()
        raise HTTPException(status_code=422, detail=exc.message) from exc


@router.get(
    "/executions/{execution_id}",
    response_model=ExecutionStatusResponse,
)
async def get_execution(
    execution_id: UUID,
    principal: CurrentPrincipal,
    handler: Annotated[GetExecutionHandler, Depends(get_execution_handler)],
) -> ExecutionStatusResponse:
    try:
        execution = await handler.handle(execution_id=execution_id, principal=principal)
    except (ResourceNotFoundError, ForbiddenError) as exc:
        raise HTTPException(status_code=404, detail="Execution not found") from exc

    return ExecutionStatusResponse(
        execution_id=execution.id,
        trace_id=execution.trace_id,
        agent_id=execution.agent_id,
        agent_version_id=execution.agent_version_id,
        status=execution.status.value,
        created_at=execution.created_at,
        started_at=execution.started_at,
        completed_at=execution.completed_at,
        error_code=execution.error_code,
    )
