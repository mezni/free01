from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID

from agent_platform.executions.domain.enums import (
    ExecutionStatus,
    TERMINAL_STATUSES,
)
from agent_platform.executions.domain.errors import (
    InvalidExecutionTransitionError,
)


@dataclass(slots=True)
class Execution:
    id: UUID
    trace_id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    requested_by: UUID
    input_payload: dict
    status: ExecutionStatus
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    started_at: datetime | None = None
    completed_at: datetime | None = None
    error_code: str | None = None
    output_payload: dict | None = None
    idempotency_key: str | None = None
    request_fingerprint: str | None = None

    @classmethod
    def queue(
        cls,
        *,
        execution_id: UUID,
        trace_id: UUID,
        tenant_id: UUID,
        agent_id: UUID,
        agent_version_id: UUID,
        requested_by: UUID,
        input_payload: dict,
        idempotency_key: str | None = None,
        request_fingerprint: str | None = None,
    ) -> "Execution":
        return cls(
            id=execution_id,
            trace_id=trace_id,
            tenant_id=tenant_id,
            agent_id=agent_id,
            agent_version_id=agent_version_id,
            requested_by=requested_by,
            input_payload=input_payload,
            status=ExecutionStatus.QUEUED,
            created_at=datetime.now(UTC),
            idempotency_key=idempotency_key,
            request_fingerprint=request_fingerprint,
        )

    def start(self) -> None:
        if self.status != ExecutionStatus.QUEUED:
            raise InvalidExecutionTransitionError()
        self.status = ExecutionStatus.RUNNING
        self.started_at = datetime.now(UTC)

    def complete(self, status: ExecutionStatus) -> None:
        if self.status != ExecutionStatus.RUNNING:
            raise InvalidExecutionTransitionError()
        if status not in TERMINAL_STATUSES:
            raise InvalidExecutionTransitionError()
        self.status = status
        self.completed_at = datetime.now(UTC)

    def complete_from_worker(
        self,
        status: str,
        error_code: str | None = None,
        output: dict | None = None,
    ) -> None:
        try:
            terminal_status = ExecutionStatus(status)
        except ValueError as exc:
            raise InvalidExecutionTransitionError() from exc
        self.complete(terminal_status)
        self.error_code = error_code
        self.output_payload = output
