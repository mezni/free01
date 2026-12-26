from typing import Literal

# Lifecycle events
QUEUED = "execution.queued"
STARTED = "execution.started"
SUCCEEDED = "execution.succeeded"
FAILED = "execution.failed"

# Runtime events
AGENT_STARTED = "agent.started"
STEP_STARTED = "agent.step.started"
STEP_COMPLETED = "agent.step.completed"

# Hook events
HOOK_STARTED = "hook.started"
HOOK_COMPLETED = "hook.completed"
HOOK_FAILED = "hook.failed"

# Tool events
AUTHORIZATION_ALLOWED = "tool.authorization.allowed"
AUTHORIZATION_DENIED = "tool.authorization.denied"
TOOL_STARTED = "tool.started"
TOOL_COMPLETED = "tool.completed"
TOOL_FAILED = "tool.failed"

# Error events
RUNTIME_ERROR = "runtime.error"
RUNTIME_TIMEOUT = "runtime.timeout"

# Category groupings
LIFECYCLE_EVENTS = {
    QUEUED,
    STARTED,
    SUCCEEDED,
    FAILED,
}
RUNTIME_EVENTS = {
    AGENT_STARTED,
    STEP_STARTED,
    STEP_COMPLETED,
}
HOOK_EVENTS = {
    HOOK_STARTED,
    HOOK_COMPLETED,
    HOOK_FAILED,
}
TOOL_EVENTS = {
    AUTHORIZATION_ALLOWED,
    AUTHORIZATION_DENIED,
    TOOL_STARTED,
    TOOL_COMPLETED,
    TOOL_FAILED,
}
ERROR_EVENTS = {
    RUNTIME_ERROR,
    RUNTIME_TIMEOUT,
}
