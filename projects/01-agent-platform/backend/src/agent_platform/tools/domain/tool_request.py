from dataclasses import dataclass, field
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ToolRequest:
    execution_id: UUID
    trace_id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    requested_by: UUID
    tool_identifier: str
    tool_version: str
    action: str
    arguments: dict[str, Any]
    idempotency_key: str | None = None
