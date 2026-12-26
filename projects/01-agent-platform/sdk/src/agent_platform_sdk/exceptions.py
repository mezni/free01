class AgentPlatformError(Exception):
    """Base SDK exception."""


class AuthenticationError(AgentPlatformError):
    pass


class AuthorizationError(AgentPlatformError):
    pass


class ResourceNotFoundError(AgentPlatformError):
    pass


class ConflictError(AgentPlatformError):
    pass


class ValidationError(AgentPlatformError):
    pass


class RateLimitError(AgentPlatformError):
    pass


class ServerError(AgentPlatformError):
    pass


class TransportError(AgentPlatformError):
    pass
