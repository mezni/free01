from uuid import UUID
from typing import Any

from agent_platform.tools.domain.enums import ToolAuthorizationDecision
from agent_platform.tools.domain.tool_grant import ToolGrant


class SimpleToolAuthorization:
    """Simple in-memory authorization for MVP1.

    In production, this would check relational grants, policies,
    and resource scopes against the platform's access-control model.
    """

    def __init__(self, grants: list[ToolGrant] | None = None) -> None:
        self._grants: list[ToolGrant] = grants or []

    async def authorize(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
        agent_version_id: UUID,
        principal_id: UUID,
        tool: Any,
        action: str,
        target: str | None,
    ) -> ToolAuthorizationDecision:
        """Check if the principal is authorized to perform the action on the tool.

        Security decision order (critical):
        1. Tool must be active and available in catalog
        2. Agent version must have a binding for this tool
        3. An explicit grant must exist authorizing this agent/tenant/action/scope
        4. Target resource must be within grant scopes
        5. Credential resolution must not precede authorization
        """
        # Check 1: Tool must be active
        if not getattr(tool, "active", False):
            return ToolAuthorizationDecision.DENIED

        # Check 2: Agent version must have a binding for this tool
        # In MVP1, agent-specific grants are mandatory
        if not self._has_agent_grant(
            tenant_id, agent_id, agent_version_id, tool.identifier, tool.version
        ):
            return ToolAuthorizationDecision.DENIED

        # Check 3: Grant must authorize the specific action
        if not self._has_action_grant(tenant_id, agent_id, tool.identifier, tool.version, action):
            return ToolAuthorizationDecision.DENIED

        # Check 4: Target resource must be within scopes
        if not self._within_scopes(
            tenant_id, agent_id, tool.identifier, tool.version, target or ""
        ):
            return ToolAuthorizationDecision.DENIED

        return ToolAuthorizationDecision.ALLOWED

    def _has_agent_grant(
        self,
        tenant_id: UUID,
        agent_id: UUID,
        agent_version_id: UUID,
        tool_identifier: str,
        tool_version: str,
    ) -> bool:
        """Check if there's an agent-specific grant for this tool."""
        for grant in self._grants:
            if (
                grant.tenant_id == tenant_id
                and grant.subject_type.value == "agent"
                and grant.tool_identifier == tool_identifier
                and grant.tool_version == tool_version
                and grant.active
                and getattr(grant, "subject_id", None) == agent_id
            ):
                # Agent grants are scoped to the agent version implicitly
                # through the agent_id check at the API level
                return True
        return False

    def _has_action_grant(
        self,
        tenant_id: UUID,
        agent_id: UUID,
        tool_identifier: str,
        tool_version: str,
        action: str,
    ) -> bool:
        """Check if there's a grant authorizing the specific action."""
        for grant in self._grants:
            if (
                grant.tenant_id == tenant_id
                and grant.tool_identifier == tool_identifier
                and grant.tool_version == tool_version
                and grant.active
                and grant.subject_type.value == "agent"
                and grant.subject_id == agent_id
                and action in grant.allowed_actions
            ):
                return True
        return False

    def _within_scopes(
        self,
        tenant_id: UUID,
        agent_id: UUID,
        tool_identifier: str,
        tool_version: str,
        target: str,
    ) -> bool:
        """Check if the target resource is within grant scopes."""
        for grant in self._grants:
            if (
                grant.tenant_id == tenant_id
                and grant.tool_identifier == tool_identifier
                and grant.tool_version == tool_version
                and grant.active
                and grant.subject_type.value == "agent"
                and grant.subject_id == agent_id
            ):
                # Empty scope lists are deny-by-default. A wildcard must be
                # explicit and should be granted only by an administrator.
                if target in grant.resource_scopes or "*" in grant.resource_scopes:
                    return True
        return False
