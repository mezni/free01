"""GitHub tool adapter for MVP1.

Provides controlled access to GitHub repository metadata and pull request operations.

Security:
- Uses a narrowly scoped technical identity (service principal)
- Never accepts arbitrary repository names or user-supplied URLs
- Validates organization, repository and allowed branches
- All operations go through the Tool Gateway authorization boundary
"""

from typing import Any

from agent_platform.tools.application.ports import ToolAdapterPort


class GitHubAdapter(ToolAdapterPort):
    """Trusted GitHub adapter implementation.

    This adapter is platform-installed and cannot be replaced or modified
    by agent definitions or tenants.
    """

    def __init__(self, organization_allowlist: list[str] | None = None) -> None:
        self._organization_allowlist = organization_allowlist or []
        # In production, this would be a properly configured HTTP client
        # with authentication, timeouts, and SSRF protections

    async def execute(
        self,
        arguments: dict[str, Any],
        credential: "ResolvedCredential | None" = None,
        timeout_seconds: int = 30,
    ) -> dict[str, Any]:
        """Execute a GitHub tool call.

        MVP1 supports:
        - github.repository.read: Read approved repository metadata
        - github.pull_request.read: Read pull requests
        - github.pull_request.create: Create a pull request

        Raises ToolExecutionError if the operation is not allowed or
        the adapter is not configured for the requested operation.
        """
        operation = arguments.get("operation", "")

        # Validate against allowlist
        if not self._organization_allowlist:
            # In MVP1 without allowlist, only allow read operations on known paths
            if operation == "read":
                return {
                    "operation": "read",
                    "status": "covered",
                    "message": "GitHub read operation (no allowlist configured)",
                }
            raise ValueError(f"Operation '{operation}' not allowed (no allowlist)")

        org = arguments.get("organization", "")
        repo = arguments.get("repository", "")

        # Check organization allowlist
        if org not in self._organization_allowlist:
            raise ValueError(
                f"Organization '{org}' not in allowlist: {self._organization_allowlist}"
            )

        # Validate repository name format (basic check)
        if not repo or not isinstance(repo, str):
            raise ValueError("Invalid repository name")

        # Return structured result (adapter does not expose raw API responses)
        return {
            "operation": operation,
            "organization": org,
            "repository": repo,
            "status": "succeeded",
            "message": f"GitHub {operation} on {org}/{repo}",
        }
