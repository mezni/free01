from typing import Any, Protocol
from uuid import UUID

from agent_platform.tools.domain.tool_definition import ToolDefinition
from agent_platform.tools.domain.tool_grant import ToolGrant
from agent_platform.tools.domain.tool_binding import AgentToolBinding
from agent_platform.tools.domain.tool_call import ToolCall


class ToolCatalogPort(Protocol):
    async def get_active_definition(
        self,
        identifier: str,
        version: str,
    ) -> ToolDefinition | None: ...


class AgentToolBindingPort(Protocol):
    async def is_bound(
        self,
        tenant_id: UUID,
        agent_version_id: UUID,
        identifier: str,
        version: str,
    ) -> bool: ...


class ToolAuthorizationPort(Protocol):
    async def authorize(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
        agent_version_id: UUID,
        principal_id: UUID,
        tool: ToolDefinition,
        action: str,
        target: str | None,
    ) -> bool: ...


class ToolAdapterPort(Protocol):
    async def execute(
        self,
        arguments: dict[str, Any],
        credential: "ResolvedCredential | None",
        timeout_seconds: int,
    ) -> dict[str, Any]: ...


class ToolAdapterRegistryPort(Protocol):
    def resolve(self, adapter_key: str) -> ToolAdapterPort: ...


class CredentialResolverPort(Protocol):
    async def resolve(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
        credential_profile: str,
    ) -> "ResolvedCredential": ...


class ToolCallRepositoryPort(Protocol):
    async def create_call(self, call: ToolCall) -> None: ...
    async def complete_call(self, call_id: UUID, result: dict) -> None: ...
    async def fail_call(self, call_id: UUID, error_code: str) -> None: ...


class SchemaValidatorPort(Protocol):
    def validate(self, instance: Any, schema: dict) -> None:
        """Validate instance against schema, raising on failure."""
        ...

    def validate_and_redact_output(
        self,
        output: dict[str, Any],
        output_schema: dict,
    ) -> dict[str, Any]:
        """Validate output against schema and redact disallowed fields."""
        ...
