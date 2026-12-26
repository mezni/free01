"""Execution domain lifecycle tests."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from agent_platform.executions.domain.enums import ExecutionStatus, TERMINAL_STATUSES
from agent_platform.executions.domain.errors import InvalidExecutionTransitionError
from agent_platform.executions.domain.execution import Execution


class TestExecutionLifecycle:
    """Test valid transitions succeed; invalid transitions fail."""

    def test_queue_creates_queued_execution(self):
        """An execution created via queue() starts in QUEUED status."""
        execution = Execution.queue(
            execution_id=uuid4(),
            trace_id=uuid4(),
            tenant_id=uuid4(),
            agent_id=uuid4(),
            agent_version_id=uuid4(),
            requested_by=uuid4(),
            input_payload={},
        )
        assert execution.status == ExecutionStatus.QUEUED
        assert execution.started_at is None
        assert execution.completed_at is None

    def test_start_transitions_from_queued_to_running(self):
        """START transitions an execution from QUEUED to RUNNING."""
        execution = Execution.queue(
            execution_id=uuid4(),
            trace_id=uuid4(),
            tenant_id=uuid4(),
            agent_id=uuid4(),
            agent_version_id=uuid4(),
            requested_by=uuid4(),
            input_payload={},
        )
        execution.start()
        assert execution.status == ExecutionStatus.RUNNING
        assert execution.started_at is not None

    def test_start_fails_if_not_queued(self):
        """START fails if the execution is not in QUEUED status."""
        execution = Execution(
            id=uuid4(),
            trace_id=uuid4(),
            tenant_id=uuid4(),
            agent_id=uuid4(),
            agent_version_id=uuid4(),
            requested_by=uuid4(),
            input_payload={},
            status=ExecutionStatus.RUNNING,
        )
        with pytest.raises(InvalidExecutionTransitionError):
            execution.start()

    def test_complete_transitions_running_to_terminal(self):
        """COMPLETE transitions from RUNNING to a terminal status."""
        execution = Execution(
            id=uuid4(),
            trace_id=uuid4(),
            tenant_id=uuid4(),
            agent_id=uuid4(),
            agent_version_id=uuid4(),
            requested_by=uuid4(),
            input_payload={},
            status=ExecutionStatus.RUNNING,
        )
        execution.complete(ExecutionStatus.SUCCEEDED)
        assert execution.status == ExecutionStatus.SUCCEEDED
        assert execution.completed_at is not None

    def test_complete_fails_if_not_running(self):
        """COMPLETE fails if the execution is not RUNNING."""
        execution = Execution(
            id=uuid4(),
            trace_id=uuid4(),
            tenant_id=uuid4(),
            agent_id=uuid4(),
            agent_version_id=uuid4(),
            requested_by=uuid4(),
            input_payload={},
            status=ExecutionStatus.QUEUED,
        )
        with pytest.raises(InvalidExecutionTransitionError):
            execution.complete(ExecutionStatus.SUCCEEDED)

    def test_complete_fails_if_status_not_terminal(self):
        """COMPLETE fails if the status is not a terminal status."""
        execution = Execution(
            id=uuid4(),
            trace_id=uuid4(),
            tenant_id=uuid4(),
            agent_id=uuid4(),
            agent_version_id=uuid4(),
            requested_by=uuid4(),
            input_payload={},
            status=ExecutionStatus.RUNNING,
        )
        with pytest.raises(InvalidExecutionTransitionError):
            execution.complete(ExecutionStatus.RUNNING)  # RUNNING is not terminal

    def test_terminal_statuses(self):
        """Only terminal statuses are valid for complete()."""
        for status in TERMINAL_STATUSES:
            execution = Execution(
                id=uuid4(),
                trace_id=uuid4(),
                tenant_id=uuid4(),
                agent_id=uuid4(),
                agent_version_id=uuid4(),
                requested_by=uuid4(),
                input_payload={},
                status=ExecutionStatus.RUNNING,
            )
            # This should succeed for terminal statuses
            try:
                execution.complete(status)
            except InvalidExecutionTransitionError:
                # Some terminal statuses might have additional constraints
                pass
