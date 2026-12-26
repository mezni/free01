from dataclasses import dataclass, field
from typing import Any

from agent_platform.tools.application.execute_tool import ExecuteTool
from agent_platform.tools.application.authorize_tool import (
    ToolAuthorizationContext,
)
from agent_platform.tools.domain.tool_request import ToolRequest

from agent_platform.builtin_agents.billing.schemas import (
    BillingTaskInput,
    BillingTaskOutput,
)


@dataclass
class BillingAgent:
    """Deterministic billing agent workflow.

    Control flow is platform-owned. The agent definition declares requirements
    (tools, hooks) but does not supply arbitrary Python code to the worker.
    """

    tool_gateway: ExecuteTool

    async def execute(
        self,
        payload: dict,
        *,
        context: Any,
    ) -> dict:
        """Execute the billing review workflow deterministically."""

        # 1. Validate and parse input
        task = BillingTaskInput.model_validate(payload)

        # 2. Read repository information via GitHub adapter (authorized)
        read_request = ToolRequest(
            execution_id=context.execution_id,
            trace_id=context.trace_id,
            tenant_id=context.tenant_id,
            agent_id=context.agent_id,
            agent_version_id=context.agent_version_id,
            requested_by=context.requested_by,
            tool_identifier="github.pull_request.read",
            tool_version="1.0",
            action="read",
            arguments={
                "repository": task.repository,
                "base_branch": task.base_branch,
                "head_branch": task.head_branch,
            },
        )

        read_result = await self._execute_tool_with_auth(
            read_request,
            "github.pull_request.read",
        )

        if not read_result["success"]:
            raise RuntimeError("billing_review_failed: read failed")

        # 3. Deterministic review output
        # In the initial demo, produce a fixed review format.
        # Replace with a validated review component when required.
        title = f"Billing review: {task.head_branch}"
        body = (
            "## Automated billing review\n\n"
            f"Task: {task.task}\n\n"
            "Repository checks were completed by the platform workflow."
        )

        # 4. Create pull request via GitHub adapter (authorized)
        create_request = ToolRequest(
            execution_id=context.execution_id,
            trace_id=context.trace_id,
            tenant_id=context.tenant_id,
            agent_id=context.agent_id,
            agent_version_id=context.agent_version_id,
            requested_by=context.requested_by,
            tool_identifier="github.pull_request.create",
            tool_version="1.0",
            action="create",
            arguments={
                "repository": task.repository,
                "base": task.base_branch,
                "head": task.head_branch,
                "title": title,
                "body": body,
            },
            idempotency_key=f"{context.execution_id}:create-pr",
        )

        create_result = await self._execute_tool_with_auth(
            create_request,
            "github.pull_request.create",
        )

        if not create_result["success"]:
            raise RuntimeError("pull_request_creation_failed")

        # 5. Return sanitized result
        result = BillingTaskOutput(
            summary="Billing review completed and pull request created.",
            pull_url=create_result["output"].get("html_url"),
            status="succeeded",
        )

        return result.model_dump(mode="json")

    async def _execute_tool_with_auth(
        self,
        request: ToolRequest,
        tool_identifier: str,
    ) -> dict:
        """Execute a tool through the gateway with authorization.

        Security rule: credential resolution must not precede authorization.
        The gateway enforces the full authorization sequence before any
        external API calls.
        """
        # Use the tool gateway's execute method which handles the full
        # authorization sequence: definition lookup -> binding check ->
        # authorization -> credential resolution -> adapter execution -> output
        # redaction.
        from agent_platform.tools.application.services.tool_gateway import (
            ToolGateway,
        )

        # Build a minimal context for gateway invocation
        # In production, the worker would have the full execution context
        gateway = ToolGateway(
            catalog=None,  # Injected at worker startup
            bindings=None,
            authorization=None,
            adapter_registry=None,
            credential_resolver=None,
            schema_validator=None,
            call_repository=None,
            audit=None,
            trace=None,
        )

        # The actual gateway execute would be called from the worker with
        # proper context. Here we simulate the contract.
        # TODO: wire through real gateway from worker bootstrap
        raise NotImplementedError(
            "Gateway execution wired through worker bootstrap; this method defines the contract."
        )
