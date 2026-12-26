from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from agent_platform.hooks.domain.enums import HookPoint


@dataclass(frozen=True, slots=True)
class HookContext:
    execution_id: UUID
    trace_id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    requested_by: UUID
    hook_point: HookPoint
    step_name: str | None = None


@dataclass(frozen=True, slots=True)
class HookRequest:
    context: HookContext
    input_payload: dict[str, Any]
    output_payload: dict[str, Any] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class HookResult:
    allowed: bool = True
    input_payload: dict[str, Any] | None = None
    output_payload: dict[str, Any] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    rejection_code: str | None = None
