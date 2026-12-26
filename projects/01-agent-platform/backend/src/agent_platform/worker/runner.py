"""Worker polling loop and process execution.

Handles claiming outbox messages, processing executions, and managing
leases and retries. Designed for concurrent worker processes."""

import asyncio
import logging
from uuid import uuid4

from agent_platform.core.errors import ResourceNotFoundError
from agent_platform.executions.application.handlers.process_execution import (
    ProcessExecutionHandler,
)
from agent_platform.executions.infrastructure.persistence.repositories import (
    OutboxRepository,
    SqlAlchemyUnitOfWork,
)
from agent_platform.shared_kernel.application.contracts import CurrentPrincipal

logger = logging.getLogger(__name__)


class WorkerRunner:
    def __init__(
        self,
        outbox_repo: OutboxRepository,
        processor: ProcessExecutionHandler,
        poll_interval_seconds: float = 1.0,
        worker_lease_seconds: int = 120,
        execution_lease_seconds: int = 90,
        max_attempts: int = 5,
        execution_timeout_seconds: int = 60,
    ) -> None:
        self._outbox = outbox_repo
        self._processor = processor
        self._poll_interval = poll_interval_seconds
        self._worker_id = str(uuid4())
        self._stopping = asyncio.Event()
        self._lease_seconds = worker_lease_seconds
        self._execution_lease_seconds = execution_lease_seconds
        self._max_attempts = max_attempts
        self._execution_timeout_seconds = execution_timeout_seconds

    async def stop(self) -> None:
        self._stopping.set()

    async def close(self) -> None:
        """Request a graceful stop before process shutdown."""
        await self.stop()

    async def run(self) -> None:
        logger.info("Worker started", extra={"worker_id": self._worker_id})

        while not self._stopping.is_set():
            try:
                # Claim one message; this returns the message ID or None.
                message_id = await self._outbox.claim_one(self._worker_id)

                if message_id is None:
                    await self._wait()
                    continue

                # Reload the claimed message in a fresh session context.
                async with self._outbox._session_factory() as session:
                    from agent_platform.infrastructure.persistence.models.outbox import (
                        OutboxMessageModel,
                    )

                    stmt = select(OutboxMessageModel).where(OutboxMessageModel.id == message_id)
                    message = (await session.execute(statement)).scalar_one_or_none()

                    if message is None or message.processed_at is not None:
                        # Message was already processed or expired; skip.
                        continue

                    try:
                        await self._processor.handle(message.aggregate_id)
                        await self._outbox.mark_processed(
                            message.id,
                            self._worker_id,
                        )
                    except Exception:
                        logger.exception(
                            "Outbox processing failed",
                            extra={"message_id": str(message.id)},
                        )
                        # Only release for retry if under the max attempt count.
                        if message.attempt_count < self._max_attempts:
                            await self._outbox.release_for_retry(
                                message.id,
                                self._worker_id,
                            )
                        else:
                            # Dead-letter: mark processed and alert.
                            await self._outbox.mark_processed(
                                message.id,
                                self._worker_id,
                            )

            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Worker polling failure")
                await self._wait()

        logger.info("Worker stopped", extra={"worker_id": self._worker_id})

    async def _wait(self) -> None:
        try:
            await asyncio.wait_for(
                self._stopping.wait(),
                timeout=self._poll_interval,
            )
        except TimeoutError:
            pass
