from uuid import UUID
import asyncio

from agent_platform.hooks.domain.enums import (
    HookFailurePolicy,
    HookStatus,
)
from agent_platform.hooks.domain.errors import (
    HookAuthorizationError,
    HookRejectedError,
    HookTimeoutError,
)
from agent_platform.hooks.application.ports import HookEventWriter


class ExecuteHooks:
    def __init__(
        self,
        bindings,
        catalog,
        authorization,
        registry,
        policy,
        events,
    ) -> None:
        self._bindings = bindings
        self._catalog = catalog
        self._authorization = authorization
        self._registry = registry
        self._policy = policy
        self._events = events

    async def execute(self, request):
        bindings = await self._bindings.get_bindings(
            tenant_id=request.context.tenant_id,
            agent_id=request.context.agent_id,
            agent_version_id=request.context.agent_version_id,
            hook_point=request.context.hook_point,
        )

        if len(bindings) > self._policy.max_hooks_per_point:
            raise ValueError("Maximum hooks per lifecycle point exceeded")

        # Sort by execution_order then by id for deterministic ordering
        bindings = sorted(
            bindings,
            key=lambda item: (item.execution_order, str(item.id)),
        )

        current_request = request

        for binding in bindings:
            if not binding.enabled:
                continue

            # Look up the active definition from catalog
            definition = await self._catalog.get_active(
                binding.hook_identifier,
                binding.hook_version,
            )

            if definition is None or definition.status != HookStatus.ACTIVE:
                raise HookAuthorizationError()

            if definition.hook_point != binding.hook_point:
                raise HookAuthorizationError()

            # Authorization check
            allowed = await self._authorization.authorize(
                tenant_id=request.context.tenant_id,
                agent_id=request.context.agent_id,
                agent_version_id=request.context.agent_version_id,
                hook_identifier=binding.hook_identifier,
                hook_version=binding.hook_version,
            )

            if not allowed:
                raise HookAuthorizationError()

            # Resolve the handler from the trusted registry
            handler = self._registry.resolve(
                binding.hook_identifier,
                binding.hook_version,
            )

            # Apply timeout
            timeout = min(
                definition.timeout_seconds,
                self._policy.max_timeout_seconds,
            )

            try:
                result = await asyncio.wait_for(
                    handler(current_request),
                    timeout=timeout,
                )
            except TimeoutError as exc:
                await self._events.record_failed(
                    execution_id=request.context.execution_id,
                    hook_identifier=binding.hook_identifier,
                    hook_version=binding.hook_version,
                    hook_point=request.context.hook_point,
                    error_code="hook_timeout",
                    tenant_id=request.context.tenant_id,
                )
                await self._handle_failure(binding, exc)
                # After a timeout, we continue unless policy says fail
                if binding.failure_policy == HookFailurePolicy.FAIL_EXECUTION:
                    raise HookTimeoutError(
                        f"Hook {binding.hook_identifier} timed out after {timeout}s"
                    )
                # CONTINUE policy: apply default and continue
                continue

            if not result.allowed:
                await self._events.record_rejected(
                    execution_id=request.context.execution_id,
                    hook_identifier=binding.hook_identifier,
                    hook_version=binding.hook_version,
                    hook_point=request.context.hook_point,
                    rejection_code=result.rejection_code or "hook_rejected",
                    tenant_id=request.context.tenant_id,
                )
                # Authorization errors and explicit rejections always fail closed
                if binding.failure_policy == HookFailurePolicy.FAIL_EXECUTION:
                    raise HookRejectedError(result.rejection_code or "hook_rejected")
                # CONTINUE on rejection (only if policy allows)
                continue

            # Apply the hook's transformed result
            current_request = self._apply_result(
                current_request,
                result,
            )

            await self._events.record_completed(
                execution_id=request.context.execution_id,
                hook_identifier=binding.hook_identifier,
                hook_version=binding.hook_version,
                hook_point=request.context.hook_point,
                outcome="succeeded",
                tenant_id=request.context.tenant_id,
            )

        return current_request

    @staticmethod
    def _apply_result(request, result):
        from dataclasses import replace

        return replace(
            request,
            input_payload=(
                result.input_payload if result.input_payload is not None else request.input_payload
            ),
            output_payload=(
                result.output_payload
                if result.output_payload is not None
                else request.output_payload
            ),
            metadata={
                **request.metadata,
                **result.metadata,
            },
        )

    @staticmethod
    def _handle_failure(binding, exc):
        # Policy decision: FAIL_EXECUTION raises, CONTINUE silently passes
        if binding.failure_policy == HookFailurePolicy.FAIL_EXECUTION:
            raise exc

    @staticmethod
    def _safe_error_code(exc):
        if isinstance(exc, HookAuthorizationError):
            return "hook_not_authorized"
        if isinstance(exc, HookRejectedError):
            return "hook_rejected"
        return "hook_error"
