from dataclasses import dataclass
from uuid import UUID
from datetime import datetime, UTC


@dataclass
class ToolCall:
    id: UUID
    tenant_id: UUID
    execution_id: UUID
    agent_id: UUID
    tool_identifier: str
    tool_version: str
    status: str
    started_at: datetime
    completed_at: datetime | None
    idempotency_key: str | None
    arguments: dict
    output: dict | None
    error_code: str | None
