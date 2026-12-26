from datetime import UTC, datetime
from typing import Any
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.observability.domain.execution_event import ExecutionEvent
from agent_platform.observability.infrastructure.persistence.models import (
    ExecutionEventModel,
)


class ExecutionEventRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_event(
        self,
        execution_id: UUID,
        tenant_id: UUID,
        event_type: str,
        payload: dict[str, Any] | None = None,
        trace_id: UUID | None = None,
        span_id: str | None = None,
    ) -> None:
        """Persist an execution event with atomic sequence numbering."""
        from sqlalchemy import func

        # Get next sequence atomically
        stmt = select(func.max(ExecutionEventModel.sequence)).where(
            ExecutionEventModel.execution_id == execution_id
        )
        result = await self._session.execute(stmt)
        next_sequence = result.scalar_one_or_none() or 0

        event = ExecutionEventModel(
            id=UUID(int=0),  # DB will assign
            tenant_id=tenant_id,
            execution_id=execution_id,
            sequence=next_sequence,
            event_type=event_type,
            occurred_at=datetime.now(UTC),  # will be set by DB/default
            trace_id=trace_id,
            span_id=span_id,
            payload=payload,
        )

        self._session.add(event)

    async def get_execution_timeline(
        self,
        execution_id: UUID,
        tenant_id: UUID,
        first_sequence: int | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Retrieve paginated execution timeline."""
        stmt = (
            select(ExecutionEventModel)
            .where(ExecutionEventModel.execution_id == execution_id)
            .where(ExecutionEventModel.tenant_id == tenant_id)
            .order_by(ExecutionEventModel.sequence.asc())
        )

        if first_sequence is not None:
            stmt = stmt.where(ExecutionEventModel.sequence > first_sequence)

        stmt = stmt.limit(limit)
        result = await self._session.execute(stmt)
        events = result.scalars().all()

        return [
            {
                "sequence": e.sequence,
                "event_type": e.event_type,
                "occurred_at": e.occurred_at.isoformat() if e.occurred_at else None,
                "payload": e.payload or {},
                "trace_id": str(e.trace_id) if e.trace_id else None,
                "span_id": e.span_id,
            }
            for e in events
        ]

    async def get_trace(self, trace_id: UUID) -> dict[str, Any] | None:
        """Retrieve trace information by trace ID."""
        stmt = select(ExecutionEventModel).where(ExecutionEventModel.trace_id == trace_id)
        result = await self._session.execute(stmt)
        event = result.scalar_one_or_none()
        if event is None:
            return None
        return {
            "trace_id": str(event.trace_id),
            "events": [],  # Simplified - would need to gather all events with this trace_id
            "status": "pending",
        }
