from hashlib import sha256
import json
from uuid import uuid4, UUID

from agent_platform.agents.domain.enums import AccessLevel, AgentStatus, VersionStatus
from agent_platform.core.errors import (
    AuthorizationError,
    ConflictError,
    ForbiddenError,
    ResourceNotFoundError,
    ValidationError,
)
from agent_platform.executions.domain.execution import Execution
from agent_platform.security.principal import Principal


class SubmitExecutionHandler:
    """Validate and persist an execution plus its outbox message.

    The repositories passed to this handler must share the same request-scoped
    SQLAlchemy session so the execution and outbox insert commit atomically.
    """

    def __init__(
        self,
        execution_repo,
        outbox_repo,
        agent_access_service,
        agent_repo,
        version_repo,
    ) -> None:
        self._execution_repo = execution_repo
        self._outbox_repo = outbox_repo
        self._access_service = agent_access_service
        self._agent_repo = agent_repo
        self._version_repo = version_repo

    async def handle(
        self,
        agent_id: UUID,
        version_id: UUID,
        input_payload: dict,
        idempotency_key: str | None,
        principal: Principal,
    ) -> Execution:
        if not isinstance(input_payload, dict):
            raise ValidationError("input must be a JSON object")

        try:
            canonical_input = json.dumps(
                input_payload,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            )
        except (TypeError, ValueError) as exc:
            raise ValidationError("input must contain JSON-compatible values") from exc

        if len(canonical_input.encode("utf-8")) > 65_536:
            raise ValidationError("input payload exceeds 64 KB limit")

        if idempotency_key is not None:
            idempotency_key = idempotency_key.strip()
            if not idempotency_key or len(idempotency_key) > 255:
                raise ValidationError("Idempotency-Key must contain 1 to 255 characters")

        try:
            await self._access_service.require_access(
                principal=principal,
                agent_id=agent_id,
                required=AccessLevel.EXECUTE,
            )
        except ForbiddenError as exc:
            raise AuthorizationError("Insufficient EXECUTE permissions") from exc

        agent = await self._agent_repo.get_by_id(
            tenant_id=principal.tenant_id,
            agent_id=agent_id,
        )
        if agent is None:
            raise ResourceNotFoundError("Agent not found")
        if agent.status == AgentStatus.ARCHIVED:
            raise ConflictError("Archived agents cannot be executed")
        if agent.status != AgentStatus.PUBLISHED:
            raise ConflictError("Agent is not published")

        version = await self._version_repo.get_by_id(
            tenant_id=principal.tenant_id,
            agent_id=agent_id,
            version_id=version_id,
        )
        if version is None:
            raise ResourceNotFoundError("Agent version not found")
        if version.status != VersionStatus.PUBLISHED:
            raise ConflictError("Agent version is not published")

        fingerprint_payload = json.dumps(
            {
                "agent_id": str(agent_id),
                "version_id": str(version_id),
                "input": json.loads(canonical_input),
            },
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
        request_fingerprint = sha256(fingerprint_payload.encode("utf-8")).hexdigest()

        if idempotency_key is not None:
            existing = await self._execution_repo.find_by_idempotency_key(
                tenant_id=principal.tenant_id,
                requested_by=principal.user_id,
                key=idempotency_key,
            )
            if existing is not None:
                if existing.request_fingerprint == request_fingerprint:
                    return existing
                raise ConflictError("Idempotency key used with different request payload")

        execution = Execution.queue(
            execution_id=uuid4(),
            trace_id=uuid4(),
            tenant_id=principal.tenant_id,
            agent_id=agent_id,
            agent_version_id=version_id,
            requested_by=principal.user_id,
            input_payload=input_payload,
            idempotency_key=idempotency_key,
            request_fingerprint=request_fingerprint,
        )
        await self._execution_repo.add(execution)
        await self._outbox_repo.add_execution_requested(execution)
        return execution
