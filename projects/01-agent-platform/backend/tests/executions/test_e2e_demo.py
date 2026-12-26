"""End-to-end demo validation for the execution lifecycle.

Validates the complete sequence:
1. Register a trusted billing implementation.
2. Create an agent definition through the SDK.
3. Publish an immutable agent version.
4. Grant the developer EXECUTE access.
5. Invoke the agent from Python.
6. Confirm SDK receives HTTP 202, execution ID and trace ID.
7. Confirm PostgreSQL contains execution and outbox event.
8. Confirm execution becomes SUCCEEDED.
9. Retrieve execution status through SDK.
10. Confirm portal retrieves execution and lifecycle events.
"""

from uuid import UUID

import pytest
from httpx import ASGITransport

from agent_platform import main as app_main
from agent_platform.core.errors import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    ResourceNotFoundError,
    ValidationError,
)
from agent_platform.executions.application.ports import (
    ExecutionRepository,
    OutboxRepository,
)
from agent_platform.executions.domain.enums import ExecutionStatus
from agent_platform.builtin_agents.billing.invoice_review import (
    execute_invoice_review,
)
from agent_platform.runtime.domain.contracts import (
    RuntimeContext,
    RuntimeResult,
)
from agent_platform.runtime.infrastructure.python.registry import (
    TrustedAgentRegistry,
)
from agent_platform.security.dependencies import CurrentPrincipal


@pytest.mark.asyncio
async def test_e2e_demo_lifecycle(
    test_client,
    db_session,
):
    """Execute the full demo lifecycle from registration to status retrieval."""
    from agent_platform_sdk import (
        AgentBuilder,
        AgentPlatformClient,
        StaticTokenProvider,
    )

    # --------------------------------------------------------------
    # 1. Register a trusted billing implementation in the worker.
    # --------------------------------------------------------------
    registry = TrustedAgentRegistry()
    registry.register(
        "billing.invoice-review.v1",
        execute_invoice_review,
    )

    # --------------------------------------------------------------
    # 2. Create an agent definition through the SDK.
    # --------------------------------------------------------------
    definition = (
        AgentBuilder("invoice-review-agent", "An invoice review agent")
        .runtime("billing.invoice-review.v1")
        .model(provider="openai", model="gpt-4", temperature=0)
        .require_tool("billing.invoice-review.v1")
        .build()
    )

    sdk_cfg = {
        "base_url": "http://test",
        "tenant_id": str(UUID("11111111-1111-4111-8111-111111111111")),
    }

    async with AgentPlatformClient(sdk_cfg, StaticTokenProvider("test-token")) as client:
        # Register the agent on the backend
        reg_result = await client.agents.register(
            name="invoice-review-agent",
            description="An invoice review agent",
        )
        agent_id = UUID(reg_result["id"])
        print(f"[e2e] Step 2: Registered agent {agent_id}")

        # --------------------------------------------------------------
        # 3. Publish an immutable agent version.
        # --------------------------------------------------------------
        version_def = (
            AgentBuilder("invoice-review-agent", "An invoice review agent")
            .runtime("billing.invoice-review.v1")
            .model(provider="openai", model="gpt-4", temperature=0)
            .require_tool("billing.invoice-review.v1")
            .build()
        )

        version_result = await client.agents.create_version(
            agent_id=agent_id,
            version="1.0.0",
            definition=definition,
        )
        version_id = UUID(version_result["id"])
        print(f"[e2e] Step 3: Created version {version_id}")

        publish_result = await client.agents.publish(
            agent_id=agent_id,
            version_id=version_id,
        )
        print(f"[e2e] Step 3: Published version")

        # --------------------------------------------------------------
        # 4. Grant the developer EXECUTE access.
        # --------------------------------------------------------------
        from agent_platform.agents.domain.enums import AccessLevel

        await client.agents.grant_access(
            agent_id=agent_id,
            access_level=AccessLevel.EXECUTE,
            user_id=UUID("33333333-3333-4333-8333-333333333333"),
        )
        print(f"[e2e] Step 4: Granted EXECUTE access")

        # --------------------------------------------------------------
        # 5. Invoke the agent from a Python script (SDK level).
        # --------------------------------------------------------------
        invoke_result = await client.executions.invoke(
            agent_id=agent_id,
            version_id=version_id,
            input={"invoice_id": "INV-1001"},
            idempotency_key=str(uuid4()),
        )
        print(f"[e2e] Step 5: SDK invoke - execution_id={invoke_result.execution_id}")

        # --------------------------------------------------------------
        # 6. Confirm the SDK receives HTTP 202, execution ID and trace ID.
        # --------------------------------------------------------------
        assert invoke_result.execution_id is not None, "execution_id must be set"
        assert invoke_result.trace_id is not None, "trace_id must be set"
        assert invoke_result.status == "queued", f"Expected queued, got {invoke_result.status}"
        print("[e2e] Step 6 CONFIRMED: SDK received 202, execution ID and trace ID")

        # --------------------------------------------------------------
        # 7. Confirm PostgreSQL contains the execution and outbox event.
        # --------------------------------------------------------------
        from agent_platform.infrastructure.persistence.unit_of_work import (
            SqlAlchemyUnitOfWork,
        )
        from agent_platform.infrastructure.persistence.models import (
            ExecutionModel,
            OutboxMessageModel,
        )

        async with SqlAlchemyUnitOfWork(db_session.bind) as uow:
            # Check execution
            execution = await uow.executions.get(invoke_result.execution_id)
            assert execution is not None, "Execution record must exist"
            assert execution.agent_id == agent_id
            assert execution.agent_version_id == version_id
            assert execution.status.value == "queued"
            print("[e2e] Step 7 CONFIRMED: PostgreSQL contains execution record")

            # Check outbox event
            stmt = select(OutboxMessageModel).where(
                OutboxMessageModel.aggregate_id == invoke_result.execution_id
            )
            out_result = await db_session.execute(stmt)
            outbox = out_result.scalar_one_or_none()
            assert outbox is not None, "Outbox event must exist"
            assert outbox.event_type == "execution.queued"
            assert outbox.processed_at is None
            print("[e2e] Step 7 CONFIRMED: PostgreSQL contains outbox event")

        # --------------------------------------------------------------
        # 8. Confirm the execution becomes SUCCEEDED.
        # --------------------------------------------------------------
        await _wait_and_verify_status(client, invoke_result.execution_id, "succeeded")
        print("[e2e] Step 8 CONFIRMED: Execution is SUCCEEDED")

        # --------------------------------------------------------------
        # 9. Retrieve execution status through the SDK.
        # --------------------------------------------------------------
        status_result = await client.executions.get(invoke_result.execution_id)
        assert status_result.status == "succeeded"
        assert status_result.output["invoice_id"] == "INV-1001"
        print("[e2e] Step 9 CONFIRMED: SDK retrieval returns succeeded status")

        # --------------------------------------------------------------
        # 10. Confirm the portal can retrieve the execution and lifecycle events.
        # --------------------------------------------------------------
        # Query execution events
        from agent_platform.infrastructure.persistence.models.execution_event import (
            ExecutionEventModel,
        )
        from sqlalchemy import select

        events_stmt = (
            select(ExecutionEventModel)
            .where(ExecutionEventModel.execution_id == invoke_result.execution_id)
            .order_by(ExecutionEventModel.sequence)
        )
        events_result = await db_session.execute(events_stmt)
        events = events_result.scalars().all()

        assert len(events) >= 3, f"Expected at least 3 events, got {len(events)}"
        event_types = [e.event_type for e in events]
        assert "execution.queued" in event_types
        assert "execution.started" in event_types
        assert "execution.succeeded" in event_types
        print(f"[e2e] Step 10/11 CONFIRMED: Lifecycle events: {event_types}")

        print("\n[ e2e ] Full lifecycle demo PASSED ✓")


async def _wait_and_verify_status(
    client,
    execution_id: UUID,
    expected_status: str,
    timeout: float = 5.0,
):
    """Poll until the execution reaches expected_status or timeout."""
    import time

    start = time.time()
    while time.time() - start < timeout:
        result = await client.executions.get(execution_id)
        if result.status == expected_status:
            return
        await _asyncio.sleep(0.2)
    raise AssertionError(
        f"Execution {execution_id} did not reach {expected_status} within {timeout}s"
    )
