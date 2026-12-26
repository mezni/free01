"""Typed tool gateway failures."""


class ToolGatewayError(Exception):
    code = "tool_gateway_error"


class ToolUnavailableError(ToolGatewayError):
    code = "tool_unavailable"


class ToolNotDeclaredError(ToolGatewayError):
    code = "tool_not_declared"


class ToolNotAuthorizedError(ToolGatewayError):
    code = "tool_not_authorized"


class ToolConfigurationError(ToolGatewayError):
    code = "tool_configuration_error"


class ToolExecutionError(ToolGatewayError):
    code = "tool_execution_failed"
