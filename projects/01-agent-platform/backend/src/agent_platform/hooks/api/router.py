from uuid import UUID
from typing import Any
from datetime import datetime
from agent_platform.hooks.api.schemas import ExecuteHooksRequest, HookExecutionResult
from fastapi import APIRouter, Depends, HTTPException, status

from agent_platform.hooks.application.execute_hook import ExecuteHooks
from agent_platform.hooks.infrastructure.registry.registry import TrustedHookRegistry
from agent_platform.hooks.infrastructure.persistence.repositories import (
    HookCatalogRepository,
    AgentHookBindingsRepository,
)
from agent_platform.hooks.infrastructure.persistence.models import Base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

router = APIRouter(prefix="/v1/hooks", tags=["hooks"])


def get_db_session() -> AsyncSession:
    """Dependency: create a new DB session per request."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async_session = AsyncSession(engine)
    return async_session


@router.post("/execute", response_model=HookExecutionResult)
async def execute_hooks(
    request: ExecuteHooksRequest,
    session: AsyncSession = Depends(get_db_session),
):
    """Execute hooks for a given execution lifecycle point."""
    from agent_platform.hooks.application.policies import HookExecutionPolicy

    # Initialize components
    registry = TrustedHookRegistry()
    catalog = HookCatalogRepository(session)
    bindings_repo = AgentHookBindingsRepository(session)
    policy = HookExecutionPolicy()

    # For this demo, we register built-in hooks and don't have real auth
    # In production, these would be configured at startup
    from agent_platform.hooks.infrastructure.registry.builtin_hooks import (
        validate_invoice,
        sanitize_result,
    )

    registry.register("billing.validate_invoice", "1.0.0", validate_invoice)
    registry.register("billing.sanitize_result", "1.0.0", sanitize_result)

    # Get bindings for the requested hook point
    bindings = await bindings_repo.get_bindings(
        tenant_id=request.tenant_id,
        agent_id=request.agent_id,
        agent_version_id=request.agent_version_id,
        hook_point=request.hook_point,
    )

    events = None  # Would inject a real event writer

    executor = ExecuteHooks(
        bindings=bindings,
        catalog=catalog,
        authorization=lambda **_: True,  # Placeholder - real auth later
        registry=registry,
        policy=policy,
        events=events,
    )

    try:
        result = await executor.execute(request)
        return HookExecutionResult(
            success=True,
            hook_identifier="",
            hook_version="",
            outcome="succeeded",
        )
    except Exception as exc:
        return HookExecutionResult(
            success=False,
            hook_identifier="",
            hook_version="",
            outcome="failed",
            rejection_code=ExecuteHooks._safe_error_code(exc),
        )
