from dataclasses import dataclass
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ToolInvocationResult:
    call_id: UUID
    status: str
    output: dict[str, Any] | None = None
    error_code: str | None = None
