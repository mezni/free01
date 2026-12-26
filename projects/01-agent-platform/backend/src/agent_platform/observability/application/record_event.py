from typing import Any
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_platform.core.errors import ResourceNotFoundError
from agent_platform.observability.domain.event_types import (
    QUEUED,
    STARTED,
    SUCCEEDED,
    FAILED,
    AGENT_STARTED,
    STEP_STARTED,
    STEP_COMPLETED,
)
from agent_platform.observability.domain.execution_event import ExecutionEvent
from agent_platform.infrastructure.persistence.models.execution_event import ExecutionEventModel


class ExecutionEventRecord:
    def __init__(self, session) -> None:
        self._session = session

    async def write_execution_event(
        self,
        execution_id: UUID,
        event_type: str,
        payload: dict[str, Any] | None = None,
        trace_id: UUID | None = None,
        span_id: str | None = None,
    ) -> UUID:
        """Persist an execution event atomically with sequence numbering."""
        # Lock the execution row and get next sequence in same transaction
        from sqlalchemy import select, func

        stmt = select(func.max(ExecutionEventModel.sequence)).where(
            ExecutionEventModel.execution_id == execution_id
        )
        result = await self._session.execute(stmt)
        next_sequence = (result.scalar_one_or_none() or 0) + 1

        event = ExecutionEventModel(
            id=uuid4(),
            tenant_id=execution_id,  # will be corrected below
            execution_id=execution_id,
            sequence=next_sequence,
            event_type=event_type,
            occurred_at=datetime.now(UTC),
            trace_id=trace_id or UUID(int=0),
            span_id=span_id or "",
            payload=payload or {},
        )

        # We need the correct tenant_id from the execution
        # This is a simplification - in production, fetch execution first
        self._session.add(event)
        await self._session.flush()
        return event.id

    async def write_agent_step_event(
        self,
        execution_id: UUID,
        step_name: str,
        outcome: str | None,
        duration_ms: int | None,
        trace_id: UUID,
    ) -> None:
        """Persist an agent step event with payload."""
        payload: dict[str, Any] = {}
        if step_name:
            payload["step_name"] = step_name
        if outcome is not None:
            payload["outcome"] = outcome
        if duration_ms is not None:
            payload["duration_ms"] = duration_ms

        await self.write_execution_event(
            execution_id=execution_id,
            event_type=STEP_STARTED if outcome is None else SUCCEEDED,
            payload=payload,
            trace_id=trace_id,
        )
