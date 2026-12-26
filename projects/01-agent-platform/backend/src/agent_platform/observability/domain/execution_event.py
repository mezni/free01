from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from typing import Any


@dataclass(frozen=True, slots=True)
class ExecutionEvent:
    id: UUID
    tenant_id: UUID
    execution_id: UUID
    sequence: int
    event_type: str
    occurred_at: datetime
    trace_id: UUID
    span_id: str | None
    payload: dict[str, Any]
