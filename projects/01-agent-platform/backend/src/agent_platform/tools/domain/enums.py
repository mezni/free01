from enum import StrEnum


class ToolAdapterKey(StrEnum):
    GITHUB_V1 = "github.v1"
    REST_REGISTERED_API_V1 = "rest.registered_api.v1"
    MCP_REGISTERED_SERVER_V1 = "mcp.registered_server.v1"


class ToolStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class GrantSubject(StrEnum):
    AGENT = "agent"
    TEAM = "team"
    USER = "user"


class GrantAction(StrEnum):
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"


class ToolCallStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    TIMEOUT = "timeout"


class ToolAuthorizationDecision(StrEnum):
    ALLOWED = "allowed"
    DENIED = "denied"
