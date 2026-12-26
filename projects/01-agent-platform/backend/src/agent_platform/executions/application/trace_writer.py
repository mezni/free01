from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select

from agent_platform.core.errors import ResourceNotFoundError
from agent_platform.infrastructure.persistence.models.execution import ExecutionModel
from agent_platform.infrastructure.persistence.models.execution_event import (
    ExecutionEventModel,
)
from agent_platform.infrastructure.persistence.unit_of_work import SqlAlchemyUnitOfWork


class TraceWriter:
    def __init__(self, uow: SqlAlchemyUnitOfWork) -> None:
        self._uow = uow

    async def record_started(self, execution_id: UUID) -> None:
        """Record an execution.started event."""
        await self._record_event(
            execution_id=execution_id,
            event_type="execution.started",
            sequence=1,
        )

    async def record_completed(
        self,
        execution: ExecutionModel,
        status: str,
        error_code: str | None = None,
    ) -> None:
        """Record a terminal event (succeeded/failed/timed_out) with output/error."""
        event_type = (
            "execution.succeeded"
            if status == "succeeded"
            else "execution.failed"
            if status == "failed"
            else "execution.timed_out"
        )
        payload = {}
        if error_code:
            payload["error_code"] = error_code
        if execution.output_payload:
            payload["output_size"] = len(execution.output_payload)

        await self._record_event(
            execution_id=execution.id,
            event_type=event_type,
            sequence=2,
            payload=payload,
        )

    async def record_worker_lost(self, execution_id: UUID) -> None:
        """Record a execution.worker_lost event."""
        await self._record_event(
            execution_id=execution_id,
            event_type="execution.worker_lost",
            sequence=3,
        )

    async def _record_event(
        self,
        execution_id: UUID,
        event_type: str,
        sequence: int,
        payload: dict | None = None,
    ) -> None:
        """Persist an execution event in the same transaction as the execution state."""
        event = ExecutionEventModel(
            id=UUID(int=0),  # Will be assigned by the database
            tenant_id=execution_id,  # Will be set by caller
            execution_id=execution_id,
            sequence=sequence,
            event_type=event_type,
            payload=payload,
            occurred_at=datetime.now(UTC),
        )

        self._uow.session.add(event)
