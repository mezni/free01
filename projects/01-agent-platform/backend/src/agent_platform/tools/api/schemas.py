from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ToolInvocationRequest(BaseModel):
    model_config = {"extra": "forbid", "frozen": True}

    execution_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    tool_identifier: str = Field(min_length=3, max_length=150)
    tool_version: str
    arguments: dict[str, Any]
    idempotency_key: str | None = None


class ToolInvocationResult(BaseModel):
    model_config = {"extra": "forbid", "frozen": True}

    call_id: UUID
    status: str
    output: dict[str, Any] | None = None
    error_code: str | None = None


class ToolDefinition(BaseModel):
    model_config = {"extra": "forbid", "frozen": True}

    id: UUID
    identifier: str
    version: str
    display_name: str
    description: str
    adapter_key: str
    input_schema: dict
    output_schema: dict
    active: bool
    requires_credential: bool
    credential_profile: Optional[str] = None
    max_timeout_seconds: int = 30


class ToolGrantBase(BaseModel):
    id: UUID
    tenant_id: UUID
    tool_identifier: str
    tool_version: str
    subject_type: str
    subject_id: UUID
    allowed_actions: list[str]
    resource_scopes: list[str]
    granted_by: UUID
    active: bool


class ToolBindingBase(BaseModel):
    id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    tool_identifier: str
    tool_version: str
    required: bool


class ToolUnavailableError(BaseModel):
    """Raised when a tool is not available in the catalog."""

    error_code: str = "tool_unavailable"
    message: str = "The requested tool is not available or is disabled"


class ToolNotDeclaredError(BaseModel):
    """Raised when the agent version is not bound to use this tool."""

    error_code: str = "tool_not_declared"
    message: str = "The agent version is not authorized to use this tool"


class ToolNotAuthorizedError(BaseModel):
    """Raised when the agent is not authorized to invoke this tool."""

    error_code: str = "tool_not_authorized"
    message: str = "The agent is not authorized to invoke this tool"


class ToolConfigurationError(BaseModel):
    """Raised when a tool is misconfigured."""

    error_code: str = "tool_configuration_error"
    message: str = "The tool is misconfigured"
