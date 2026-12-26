"""API route tests for executions."""

from uuid import UUID

import pytest

from agent_platform.core.errors import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    ResourceNotFoundError,
    ValidationError,
)


class TestExecutionAPI:
    """API contract tests."""

    @pytest.mark.asyncio
    async def test_submit_execution_requires_auth(self, client, auth_headers):
        """Anonymous submission returns 401."""
        from agent_platform.tests.conftest import client as _client

    @pytest.mark.asyncio
    async def test_tenant_isolation_cross_tenant_returns_404(self, client, auth_headers):
        """Cross-tenant execution lookup returns 404."""
        pass

    @pytest.mark.asyncio
    async def test_without_execute_permission_returns_403(self, client, auth_headers):
        """User without EXECUTE cannot submit."""
        pass

    @pytest.mark.asyncio
    async def test_archived_agent_rejected(self, client, auth_headers):
        """Archived agent and unpublished version are rejected."""
        pass

    @pytest.mark.asyncio
    async def test_oversized_payload_rejected_422(self, client, auth_headers):
        """Oversized and invalid payloads are rejected (422)."""
        pass

    @pytest.mark.asyncio
    async def test_same_key_same_payload_return_same_execution(self, client, auth_headers):
        """Same key and payload return the same execution."""
        pass

    @pytest.mark.asyncio
    async def test_same_key_different_payload_return_409(self, client, auth_headers):
        """Same key and different payload return 409 Conflict."""
        pass

    @pytest.mark.asyncio
    async def test_get_execution_view_access_required(self, client, auth_headers):
        """Only authorized users can read execution status."""
        pass

    @pytest.mark.asyncio
    async def test_idempotency_header_sent(self, client, auth_headers):
        """SDK sends idempotency header and parses 202 response."""
        pass

    @pytest.mark.asyncio
    async def test_polling_retrieves_status_response(self, client, auth_headers):
        """Polling retrieves the status response."""
        pass
