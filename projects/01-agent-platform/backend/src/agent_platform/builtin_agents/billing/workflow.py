"""Deterministic billing agent workflow.

This module defines the workflow control flow that the worker invokes.
The agent itself (BillingAgent) contains only the logic; the workflow
handles context extraction and result formatting.
"""

from agent_platform.builtin_agents.billing.implementation import BillingAgent
from agent_platform.builtin_agents.billing.schemas import BillingTaskInput


def build_billing_agent(tool_gateway) -> BillingAgent:
    """Factory to build a BillingAgent with the given tool gateway.

    The worker bootstrap injects the trusted ToolGateway instance.
    """
    return BillingAgent(tool_gateway=tool_gateway)


async def run_billing_workflow(
    tool_gateway,
    execution_context,
    raw_payload: dict,
) -> dict:
    """Entry point called by the worker during execution processing.

    Validates input, runs the deterministic billing agent workflow,
    and returns the result dict compatible with the runtime result contract.
    """
    # Parse and validate input
    try:
        validated = BillingTaskInput.model_validate(raw_payload)
    except Exception as exc:
        # Return a failure result rather than raising, so the worker
        # can finalize the execution with a failed status.
        from agent_platform.runtime.application.runtime_service import (
            RuntimeResult,
        )

        return RuntimeResult(
            output={
                "error": f"Invalid billing task input: {exc}",
                "status": "failed_validation",
            },
            metadata={},
        ).model_dump(mode="json")

    # Execute the deterministic workflow
    agent = build_billing_agent(tool_gateway)
    result = await agent.execute(raw_payload, context=execution_context)

    return result
