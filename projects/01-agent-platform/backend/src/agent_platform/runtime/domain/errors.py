class RuntimeConfigurationError(Exception):
    """Raised when the runtime is misconfigured."""


class RuntimeTimeoutError(RuntimeConfigurationError):
    """Raised when the execution times out."""


class RuntimeError(Exception):
    """Base exception for runtime failures."""
