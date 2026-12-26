from dataclasses import dataclass, field
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class RuntimeContext:
    execution_id: UUID
    trace_id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    requested_by: UUID


@dataclass(frozen=True, slots=True)
class RuntimeRequest:
    context: RuntimeContext
    definition: dict[str, Any]
    input_payload: dict[str, Any]


@dataclass(frozen=True, slots=True)
class RuntimeResult:
    output: dict[str, Any]
    metadata: dict[str, Any] = field(default_factory=dict)


class RuntimeError(Exception):
    """Base exception for runtime failures."""


class RuntimeTimeoutError(RuntimeError):
    pass


class RuntimeConfigurationError(RuntimeError):
    pass
