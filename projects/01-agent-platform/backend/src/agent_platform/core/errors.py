from typing import Any


class ApplicationError(Exception):
    code = "APPLICATION_ERROR"
    message = "An application error occurred."
    status_code = 500

    def __init__(
        self,
        message: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message or type(self).message
        self.details = details or {}
        super().__init__(self.message)


class ResourceNotFoundError(ApplicationError):
    code = "RESOURCE_NOT_FOUND"
    message = "The requested resource was not found."
    status_code = 404


class ConflictError(ApplicationError):
    code = "RESOURCE_CONFLICT"
    message = "The request conflicts with the current resource state."
    status_code = 409


class ForbiddenError(ApplicationError):
    code = "FORBIDDEN"
    message = "You are not allowed to perform this operation."
    status_code = 403


class AuthenticationError(ApplicationError):
    code = "UNAUTHENTICATED"
    message = "Authentication is required."
    status_code = 401


class ValidationError(ApplicationError):
    code = "VALIDATION_ERROR"
    message = "The request is invalid."
    status_code = 400


class AuthorizationError(ApplicationError):
    code = "AUTHORIZATION_ERROR"
    message = "Insufficient permissions."
    status_code = 403


class RateLimitError(ApplicationError):
    code = "RATE_LIMITED"
    message = "The request rate limit was exceeded."
    status_code = 429
