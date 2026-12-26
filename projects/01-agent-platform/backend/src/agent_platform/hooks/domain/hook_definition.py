from agent_platform.hooks.domain.enums import HookFailurePolicy
from dataclasses import dataclass
from uuid import UUID

from agent_platform.hooks.domain.enums import HookPoint, HookStatus


@dataclass(frozen=True, slots=True)
class HookDefinition:
    id: UUID
    identifier: str
    version: str
    description: str
    hook_point: HookPoint
    status: HookStatus
    timeout_seconds: int
    allowed_tenants: frozenset[UUID] | None = None


@dataclass(frozen=True, slots=True)
class HookBinding:
    id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    hook_identifier: str
    hook_version: str
    hook_point: HookPoint
    execution_order: int
    failure_policy: HookFailurePolicy
    enabled: bool
