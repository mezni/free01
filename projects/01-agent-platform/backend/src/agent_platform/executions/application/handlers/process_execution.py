from uuid import UUID

from agent_platform.runtime.application.runtime_service import RuntimeService
from agent_platform.runtime.domain.contracts import (
    RuntimeContext,
    RuntimeRequest,
    RuntimeTimeoutError,
)


class ProcessExecutionHandler:
    def __init__(
        self,
        unit_of_work_factory,
        runtime_service: RuntimeService,
        trace_writer,
        definition_repository,
    ) -> None:
        self._uow_factory = unit_of_work_factory
        self._runtime = runtime_service
        self._trace_writer = trace_writer
        self._definitions = definition_repository

    async def execute_claimed(self, execution, definition_loader) -> None:
        """Process a claimed execution with proper error handling.

        1. Load the immutable definition inside the failure-handling boundary.
        2. Build and execute the runtime request.
        3. Finalize the execution based on the result or error.

        The definition lookup is inside the try/except so that a missing
        or unavailable definition does not leave an execution permanently
        RUNNING.
        """
        try:
            definition = await definition_loader(execution)

            context = RuntimeContext(
                execution_id=execution.id,
                trace_id=execution.trace_id,
                tenant_id=execution.tenant_id,
                agent_id=execution.agent_id,
                agent_version_id=execution.agent_version_id,
                requested_by=execution.requested_by,
            )

            request = RuntimeRequest(
                context=context,
                definition=definition.definition,
                input_payload=execution.input_payload,
            )

            result = await self._runtime.execute(request)
        except RuntimeTimeoutError:
            await self._finalize(execution.id, "timed_out", "runtime_timeout")
        except Exception:
            # Log the exception with trace ID in the worker's restricted
            # logs; do not return exception text to the SDK or portal.
            await self._finalize(execution.id, "failed", "runtime_error")
        else:
            await self._finalize(
                execution.id,
                "succeeded",
                None,
                output=result.output,
            )

    async def _finalize(
        self,
        execution_id: UUID,
        status: str,
        error_code: str | None,
        output: dict | None = None,
    ) -> None:
        """Finalize an execution: transition state, record terminal event."""
        async with self._uow_factory() as uow:
            execution = await uow.executions.get(execution_id)

            if execution is None or execution.status.value != "running":
                # Definition lookup failed or execution already terminal;
                # do not overwrite terminal state.
                return

            # Use a domain method for the status transition rather than
            # directly assigning the status.
            execution.complete_from_worker(status, error_code, output)

            await uow.executions.update(execution)

            # Record the terminal event in the same transaction.
            await self._trace_writer.record_terminal(
                execution,
                status=status,
                error_code=error_code,
            )
            await uow.commit()

    async def handle(self, execution_id: UUID) -> None:
        """Main entry point: claim, load snapshot, and process execution."""
        async with self._uow_factory() as uow:
            # Load a stable snapshot from the database.
            execution = await uow.executions.get(execution_id)

            if execution is None:
                return

            # A duplicate delivery must not start an already-running
            # or terminal execution.
            if execution.status.value != "queued":
                return

            # Transition QUEUED -> RUNNING atomically.
            execution.start()
            await uow.executions.update(execution)

            # Record the start event before invoking the runtime.
            await self._trace_writer.record_started(execution)

            await uow.commit()

        # Resolve the exact immutable definition outside the transaction
        # so that we work with a consistent snapshot, not a moving target.
        definition = await self._definitions.get_published_version(
            tenant_id=execution.tenant_id,
            agent_id=execution.agent_id,
            version_id=execution.agent_version_id,
        )

        # Process the execution with proper error handling.
        await self.execute_claimed(execution, lambda exec_: definition)

    async def _finalize_sync(
        self,
        execution_id: UUID,
        status: str,
        error_code: str | None,
        output: dict | None = None,
    ) -> None:
        """Synchronous finalize for use within transactions."""
        async with self._uow_factory() as uow:
            execution = await uow.executions.get(execution_id)

            if execution is None or execution.status.value != "running":
                return

            execution.complete_from_worker(status, error_code, output)

            await uow.executions.update(execution)

            await self._trace_writer.record_terminal(
                execution,
                status=status,
                error_code=error_code,
            )
            await uow.commit()
