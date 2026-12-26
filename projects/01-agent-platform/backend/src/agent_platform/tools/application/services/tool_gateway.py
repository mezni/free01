from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from agent_platform.tools.domain.enums import ToolCallStatus, ToolAuthorizationDecision
from agent_platform.tools.domain.tool_call import ToolCall
from agent_platform.tools.application.ports import (
    ToolCatalogPort,
    AgentToolBindingPort,
    ToolAuthorizationPort,
    ToolAdapterPort,
    ToolAdapterRegistryPort,
    ToolCallRepositoryPort,
    SchemaValidatorPort,
)
from agent_platform.tools.application.errors import (
    ToolConfigurationError,
    ToolExecutionError,
    ToolNotAuthorizedError,
    ToolNotDeclaredError,
    ToolUnavailableError,
)
from agent_platform.tools.application.contracts import ToolInvocationResult
from agent_platform.secrets.domain.references import SecretValue as ResolvedCredential


class ToolGateway:
    """The Tool Gateway - the only supported route from agent execution to external capabilities.

    Security boundary: every tool invocation passes through centralized authorization,
    regardless of what the agent definition declares.
    """

    def __init__(
        self,
        catalog: ToolCatalogPort,
        bindings: AgentToolBindingPort,
        authorization: ToolAuthorizationPort,
        adapter_registry: ToolAdapterRegistryPort,
        credential_resolver,
        schema_validator: SchemaValidatorPort,
        call_repository: ToolCallRepositoryPort,
        audit,
        trace,
    ) -> None:
        self.catalog = catalog
        self.bindings = bindings
        self.authorization = authorization
        self.adapter_registry = adapter_registry
        self.credential_resolver = credential_resolver
        self.schema_validator = schema_validator
        self.call_repository = call_repository
        self.audit = audit
        self.trace = trace

    async def invoke(self, context, request):
        """Execute a tool invocation through the authorized gateway.

        Context must provide: tenant_id, agent_id, agent_version_id, user_id
        Request provides: tool_identifier, tool_version, arguments, idempotency_key
        """
        # Step 1: Resolve the tool definition from catalog
        definition = await self.catalog.get_active_definition(
            request.tool_identifier,
            request.tool_version,
        )
        if definition is None:
            raise ToolUnavailableError()

        # Step 2: Check if the agent version has a binding for this tool
        bound = await self.bindings.is_bound(
            context.tenant_id,
            context.agent_version_id,
            definition.identifier,
            definition.version,
        )
        if not bound:
            raise ToolNotDeclaredError()

        # Step 3: Validate arguments against the tool's input schema
        self.schema_validator.validate(request.arguments, definition.input_schema)

        # Step 4: Authorization - check permissions before any credential access
        action, target = self._extract_authorized_operation(
            definition.identifier,
            request.arguments,
        )

        principal_id = getattr(context, "user_id", None) or getattr(context, "requested_by", None)
        if principal_id is None:
            raise ToolNotAuthorizedError()

        auth_result = await self.authorization.authorize(
            tenant_id=context.tenant_id,
            agent_id=context.agent_id,
            agent_version_id=context.agent_version_id,
            principal_id=principal_id,
            tool=definition,
            action=action,
            target=target,
        )

        if auth_result not in (True, ToolAuthorizationDecision.ALLOWED):
            raise ToolNotAuthorizedError()

        # Step 5: Credential resolution (only after authorization passes)
        credential = None
        if definition.requires_credential:
            if not definition.credential_profile:
                raise ToolConfigurationError()

            credential = await self.credential_resolver.resolve(
                tenant_id=context.tenant_id,
                agent_id=context.agent_id,
                credential_profile=definition.credential_profile,
            )

        # Step 6: Resolve the trusted adapter
        adapter = self.adapter_registry.resolve(definition.adapter_key)

        # Step 7: Execute the adapter
        call_id = uuid4()
        started_at = datetime.now(UTC)

        # Persist the tool call record before executing the adapter
        tool_call = ToolCall(
            id=call_id,
            tenant_id=context.tenant_id,
            execution_id=context.execution_id,
            agent_id=context.agent_id,
            tool_identifier=definition.identifier,
            tool_version=definition.version,
            status=ToolCallStatus.RUNNING,
            started_at=started_at,
            completed_at=None,
            idempotency_key=request.idempotency_key,
            arguments=request.arguments,
            output=None,
            error_code=None,
        )
        await self.call_repository.create_call(tool_call)

        try:
            raw_result = await adapter.execute(
                arguments=request.arguments,
                credential=credential,
                timeout_seconds=definition.max_timeout_seconds,
            )

            # Step 8: Validate and redact output
            safe_result = self.schema_validator.validate_and_redact_output(
                raw_result,
                definition.output_schema,
            )

            completed_at = datetime.now(UTC)

            # Persist success
            await self.call_repository.complete_call(
                call_id=call_id,
                result={
                    **safe_result,
                    "tool_duration_ms": int((completed_at - started_at).total_seconds() * 1000),
                },
            )

            # Record audit success
            await self.audit.record_success(
                context=context,
                definition=definition,
                call_id=call_id,
                duration_ms=int((completed_at - started_at).total_seconds() * 1000),
            )

            # Trace event
            await self.trace.tool_invocation_succeeded(
                call_id=call_id,
                tool_identifier=definition.identifier,
                tool_version=definition.version,
                output=safe_result,
                duration_ms=int((completed_at - started_at).total_seconds() * 1000),
            )

            return ToolInvocationResult(
                call_id=call_id,
                status="succeeded",
                output=safe_result,
            )

        except Exception as exc:
            completed_at = datetime.now(UTC)

            # Persist failure
            await self.call_repository.fail_call(
                call_id=call_id,
                error_code="tool_execution_failed",
            )

            # Record audit failure
            await self.audit.record_failure(
                context=context,
                definition=definition,
                call_id=call_id,
                error_code="tool_execution_failed",
                duration_ms=int((completed_at - started_at).total_seconds() * 1000),
            )

            # Trace event
            await self.trace.tool_invocation_failed(
                call_id=call_id,
                tool_identifier=definition.identifier,
                tool_version=definition.version,
                error_code="tool_execution_failed",
                duration_ms=int((completed_at - started_at).total_seconds() * 1000),
            )

            raise ToolExecutionError()

        finally:
            # Clean up credential - do not mask primary exception
            if credential is not None:
                try:
                    await credential.close()
                except Exception:
                    pass

    def _extract_authorized_operation(
        self,
        tool_identifier: str,
        arguments: dict[str, Any],
    ) -> tuple[str, str | None]:
        """Extract the authorized action and target from tool arguments.

        This must be tool-specific and must not trust arbitrary action/target
        supplied independently by the caller.
        """
        # Simple extraction based on tool identifier
        # In production, this would be tool-type-specific logic
        if tool_identifier == "github.pull_request.read":
            return ("read", arguments.get("repository", ""))
        if tool_identifier == "github.pull_request.create":
            return ("write", arguments.get("repository", ""))
        if tool_identifier == "github.repository.read":
            return ("read", arguments.get("repository", ""))
        if tool_identifier.startswith("rest."):
            method = str(arguments.get("method", "GET")).upper()
            action = "read" if method in {"GET", "HEAD"} else "write"
            return (action, arguments.get("registered_operation", ""))
        else:
            # Default: read operation, no specific target
            return (ToolAuthorizationDecision.READ.value, None)
