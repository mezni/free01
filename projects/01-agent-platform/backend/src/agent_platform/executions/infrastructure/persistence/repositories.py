from datetime import UTC, datetime, timedelta
import json
from uuid import UUID, uuid4

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker

from agent_platform.executions.domain.execution import Execution
from agent_platform.executions.domain.enums import ExecutionStatus
from agent_platform.executions.domain.errors import InvalidExecutionTransitionError
from agent_platform.infrastructure.persistence.models.execution import ExecutionModel
from agent_platform.infrastructure.persistence.models.outbox import OutboxMessageModel


class ExecutionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, execution_id: UUID) -> Execution | None:
        result = await self._session.get(ExecutionModel, execution_id)
        if result is None:
            return None
        return self._to_domain(result)

    async def get_for_tenant(
        self,
        *,
        execution_id: UUID,
        tenant_id: UUID,
    ) -> Execution | None:
        statement = select(ExecutionModel).where(
            ExecutionModel.id == execution_id,
            ExecutionModel.tenant_id == tenant_id,
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model is not None else None

    async def find_by_idempotency_key(
        self,
        tenant_id: UUID,
        requested_by: UUID,
        key: str,
    ) -> Execution | None:
        stmt = (
            select(ExecutionModel)
            .where(ExecutionModel.tenant_id == tenant_id)
            .where(ExecutionModel.requested_by == requested_by)
            .where(ExecutionModel.idempotency_key == key)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return self._to_domain(row)

    async def add(self, execution: Execution) -> None:
        model = self._to_model(execution)
        self._session.add(model)

    async def update(self, execution: Execution) -> None:
        model = await self._session.get(ExecutionModel, execution.id)
        if model is None or model.tenant_id != execution.tenant_id:
            return
        model.status = execution.status.value
        model.started_at = execution.started_at
        model.completed_at = execution.completed_at
        model.output_payload = (
            json.dumps(execution.output_payload, sort_keys=True)
            if execution.output_payload is not None
            else None
        )
        model.error_code = execution.error_code
        model.worker_id = getattr(execution, "worker_id", None)

    def _to_domain(self, model: ExecutionModel) -> Execution:
        return Execution(
            id=model.id,
            trace_id=model.trace_id,
            tenant_id=model.tenant_id,
            agent_id=model.agent_id,
            agent_version_id=model.agent_version_id,
            requested_by=model.requested_by,
            input_payload=(
                json.loads(model.input_payload)
                if isinstance(model.input_payload, str)
                else model.input_payload
            ),
            status=ExecutionStatus(model.status),
            created_at=model.created_at,
            started_at=model.started_at,
            completed_at=model.completed_at,
            error_code=model.error_code,
            output_payload=(
                json.loads(model.output_payload) if model.output_payload is not None else None
            ),
            idempotency_key=model.idempotency_key,
            request_fingerprint=model.request_fingerprint,
        )

    def _to_model(self, execution: Execution) -> ExecutionModel:
        from datetime import UTC, datetime

        return ExecutionModel(
            id=execution.id,
            tenant_id=execution.tenant_id,
            agent_id=execution.agent_id,
            agent_version_id=execution.agent_version_id,
            requested_by=execution.requested_by,
            trace_id=execution.trace_id,
            status=execution.status.value,
            input_payload=json.dumps(execution.input_payload, sort_keys=True),
            output_payload=(
                json.dumps(execution.output_payload, sort_keys=True)
                if execution.output_payload is not None
                else None
            ),
            created_at=execution.created_at,
            started_at=execution.started_at,
            completed_at=execution.completed_at,
            error_code=execution.error_code,
            idempotency_key=execution.idempotency_key,
            request_fingerprint=execution.request_fingerprint,
        )


class OutboxRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_execution_requested(self, execution: Execution) -> None:
        message = OutboxMessageModel(
            id=uuid4(),
            tenant_id=execution.tenant_id,
            aggregate_id=execution.id,
            event_type="execution.requested",
            payload=json.dumps(
                {
                    "execution_id": str(execution.id),
                    "tenant_id": str(execution.tenant_id),
                    "trace_id": str(execution.trace_id),
                },
                sort_keys=True,
            ),
            created_at=datetime.now(UTC),
            published_at=None,
            attempt_count=0,
        )
        self._session.add(message)

    async def claim_one(
        self,
        worker_id: str,
        lease_seconds: int = 120,
    ) -> UUID | None:
        """Claim the oldest unprocessed, unclaimed or expired-lease message.

        Returns the message ID, or None if no message is available.
        The caller must reload the message after the transaction commits.
        """
        now = datetime.now(UTC)

        statement = (
            select(OutboxMessageModel)
            .where(
                OutboxMessageModel.processed_at.is_(None),
                or_(
                    OutboxMessageModel.lease_expires_at.is_(None),
                    OutboxMessageModel.lease_expires_at < now,
                ),
            )
            .order_by(OutboxMessageModel.created_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        )

        async with self._session.begin():
            message = (await self._session.execute(statement)).scalar_one_or_none()

            if message is None:
                return None

            message.claimed_by = worker_id
            message.claimed_at = now
            message.lease_expires_at = now + timedelta(seconds=lease_seconds)
            message.attempt_count += 1

            await self._session.flush()

            return message.id

    async def mark_processed(self, message_id: UUID, worker_id: str) -> None:
        """Mark a message as processed after successful handling."""
        statement = select(OutboxMessageModel).where(OutboxMessageModel.id == message_id)
        message = (await self._session.execute(statement)).scalar_one_or_none()

        if message is None:
            return

        message.processed_at = datetime.now(UTC)
        # Clear the claim since it's been processed
        message.claimed_by = None
        message.claimed_at = None
        message.lease_expires_at = None

    async def release_for_retry(self, message_id: UUID, worker_id: str) -> None:
        """Release a claim for retry, resetting the lease."""
        statement = select(OutboxMessageModel).where(OutboxMessageModel.id == message_id)
        message = (await self._session.execute(statement)).scalar_one_or_none()

        if message is None:
            return

        # Only release if this is still the claimed worker's message
        if message.claimed_by == worker_id:
            message.claimed_by = None
            message.claimed_at = None
            message.lease_expires_at = None
            # Increment attempt count on release for retry
            message.attempt_count += 1


class SqlAlchemyUnitOfWork:
    """Concrete unit of work using SQLAlchemy AsyncSession."""

    def __init__(self, session_factory) -> None:
        self._session_factory = session_factory

    async def __aenter__(self) -> "SqlAlchemyUnitOfWork":
        self._session = self._session_factory()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: object | None,
    ) -> None:
        if self._session is None:
            return

        try:
            if exc_type is not None:
                await self._session.rollback()
            else:
                await self._session.commit()
        finally:
            await self._session.close()
            self._session = None

    async def commit(self) -> None:
        if self._session is None:
            raise RuntimeError("Unit of Work is not active")

        await self._session.commit()

    async def rollback(self) -> None:
        if self._session is None:
            raise RuntimeError("Unit of Work is not active")

        await self._session.rollback()
