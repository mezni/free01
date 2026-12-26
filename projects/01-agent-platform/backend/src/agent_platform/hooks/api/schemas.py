from datetime import datetime
from typing import Any
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class HookReference(BaseModel):
    model_config = {"extra": "forbid", "frozen": True}

    identifier: str = Field(min_length=1, max_length=128)
    version: str = Field(min_length=1, max_length=32)
    point: str = Field(
        min_length=1,
        max_length=32,
    )
    order: int = Field(default=0, ge=0)


class HookDefinition(BaseModel):
    model_config = {"extra": "forbid", "frozen": True}

    hooks: tuple[HookReference, ...] = ()


class HookCatalogEntry(BaseModel):
    identifier: str
    version: str
    description: str
    hook_point: str
    status: str
    timeout_seconds: int
    allowed_tenants: Optional[list[str]] = None


class HookBindingCreate(BaseModel):
    hook_identifier: str
    hook_version: str
    hook_point: str
    execution_order: int = 0
    failure_policy: str = "fail_execution"
    enabled: bool = True


class HookBindingResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    hook_identifier: str
    hook_version: str
    hook_point: str
    execution_order: int
    failure_policy: str
    enabled: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ExecuteHooksRequest(BaseModel):
    execution_id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    hook_point: str
    input_payload: dict[str, Any]
    output_payload: dict[str, Any] | None = None
    trace_id: UUID | None = None


class HookExecutionResult(BaseModel):
    success: bool
    hook_identifier: str
    hook_version: str
    outcome: str | None = None
    rejection_code: Optional[str] = None
    duration_ms: Optional[int] = None
