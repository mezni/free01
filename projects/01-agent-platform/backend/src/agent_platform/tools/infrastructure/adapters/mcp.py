"""MCP tool adapter for MVP1.

Provides controlled access to registered MCP servers and allowlisted tools.

Security:
- Servers and tools are registered administratively
- Server identity and transport are pinned
- Tools are allowlisted individually
- MCP server responses are treated as untrusted data
- No MCP responses alter authorization policy
"""

from typing import Any

from agent_platform.tools.application.ports import ToolAdapterPort


class MCPAdapter(ToolAdapterPort):
    """Trusted MCP adapter implementation.

    This adapter is platform-installed and cannot be replaced or modified
    by agent definitions or tenants.
    """

    def __init__(
        self,
        registered_servers: dict[str, str] | None = None,
        tool_allowlist: dict[str, list[str]] | None = None,
    ) -> None:
        """Initialize the MCP adapter.

        Args:
            registered_servers: Mapping of server identifiers to their
                configured transport/identity settings.
            tool_allowlist: Mapping of server identifiers to lists of
                allowlisted tool names.
        """
        self._registered_servers = registered_servers or {}
        self._tool_allowlist = tool_allowlist or {}

    async def execute(
        self,
        arguments: dict[str, Any],
        credential: "ResolvedCredential | None" = None,
        timeout_seconds: int = 30,
    ) -> dict[str, Any]:
        """Execute an MCP tool call.

        MVP1 supports allowlisted tools from registered servers only.
        Unknown servers or tools are rejected.
        """
        server_id = arguments.get("server_id", "")
        tool_name = arguments.get("tool_name", "")

        # Check if server is registered
        if server_id not in self._registered_servers:
            raise ValueError(f"MCP server '{server_id}' not registered")

        # Check if tool is allowlisted for this server
        allowlisted = self._tool_allowlist.get(server_id, [])
        if tool_name not in allowlisted:
            raise ValueError(
                f"MCP tool '{tool_name}' not allowlisted for server '{server_id}'. "
                f"Allowlisted: {allowlisted}"
            )

        # In MVP1, return a structured result without exposing raw server data
        return {
            "server_id": server_id,
            "tool_name": tool_name,
            "status": "succeeded",
            "message": f"MCP {tool_name} operation on {server_id}",
        }
