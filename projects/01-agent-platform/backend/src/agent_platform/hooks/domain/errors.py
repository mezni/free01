class HookAuthorizationError(Exception):
    """Raised when a hook is not authorized for the given agent/tenant/context."""


class HookRejectedError(Exception):
    """Raised when a hook explicitly rejects the input/output."""


class HookTimeoutError(Exception):
    """Raised when a hook execution exceeds its allowed timeout."""


class HookValidationError(Exception):
    """Raised when a hook result or transformation is invalid."""


class HookExecutionError(Exception):
    """Raised for unexpected hook execution failures."""
