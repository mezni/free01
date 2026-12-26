from typing import Any, Protocol
from typing import Protocol
from uuid import UUID


class ExecutionEventRepository(Protocol):
    async def add_event(
        self,
        execution_id: UUID,
        tenant_id: UUID,
        event_type: str,
        payload: dict[str, Any] | None = None,
        trace_id: UUID | None = None,
        span_id: str | None = None,
    ) -> None: ...

    async def get_execution_timeline(
        self,
        execution_id: UUID,
        tenant_id: UUID,
        first_sequence: int | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]: ...

    async def get_trace(self, trace_id: UUID) -> dict[str, Any] | None: ...


class EventWriter(Protocol):
    async def write_execution_event(
        self,
        execution_id: UUID,
        event_type: str,
        payload: dict[str, Any] | None = None,
    ) -> None: ...

    async def write_agent_step_event(
        self,
        execution_id: UUID,
        step_name: str,
        outcome: str | None,
        duration_ms: int | None,
        trace_id: UUID,
    ) -> None: ...
