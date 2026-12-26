from uuid import uuid4

import pytest

from agent_platform.tools.application.authorization import SimpleToolAuthorization
from agent_platform.tools.domain.enums import ToolAuthorizationDecision
from agent_platform.tools.domain.tool_grant import ToolGrant, ToolGrantSubject


@pytest.mark.asyncio
async def test_tool_grant_is_scoped_to_the_exact_agent() -> None:
    tenant_id = uuid4()
    granted_agent_id = uuid4()
    other_agent_id = uuid4()
    version_id = uuid4()
    grant = ToolGrant(
        id=uuid4(),
        tenant_id=tenant_id,
        tool_identifier="github.pull_request.create",
        tool_version="1.0",
        subject_type=ToolGrantSubject.AGENT,
        subject_id=granted_agent_id,
        allowed_actions=("write",),
        resource_scopes=("acme/billing-service",),
        granted_by=uuid4(),
        active=True,
    )
    tool = type(
        "Tool",
        (),
        {
            "active": True,
            "identifier": "github.pull_request.create",
            "version": "1.0",
        },
    )()
    authorization = SimpleToolAuthorization([grant])

    allowed = await authorization.authorize(
        tenant_id=tenant_id,
        agent_id=granted_agent_id,
        agent_version_id=version_id,
        principal_id=uuid4(),
        tool=tool,
        action="write",
        target="acme/billing-service",
    )
    denied = await authorization.authorize(
        tenant_id=tenant_id,
        agent_id=other_agent_id,
        agent_version_id=version_id,
        principal_id=uuid4(),
        tool=tool,
        action="write",
        target="acme/billing-service",
    )

    assert allowed == ToolAuthorizationDecision.ALLOWED
    assert denied == ToolAuthorizationDecision.DENIED


@pytest.mark.asyncio
async def test_tool_grant_rejects_action_and_resource_outside_scope() -> None:
    tenant_id = uuid4()
    agent_id = uuid4()
    grant = ToolGrant(
        id=uuid4(),
        tenant_id=tenant_id,
        tool_identifier="github.pull_request.create",
        tool_version="1.0",
        subject_type=ToolGrantSubject.AGENT,
        subject_id=agent_id,
        allowed_actions=("read",),
        resource_scopes=("acme/billing-service",),
        granted_by=uuid4(),
        active=True,
    )
    tool = type(
        "Tool",
        (),
        {
            "active": True,
            "identifier": "github.pull_request.create",
            "version": "1.0",
        },
    )()
    authorization = SimpleToolAuthorization([grant])

    decision = await authorization.authorize(
        tenant_id=tenant_id,
        agent_id=agent_id,
        agent_version_id=uuid4(),
        principal_id=uuid4(),
        tool=tool,
        action="write",
        target="acme/other-repository",
    )

    assert decision == ToolAuthorizationDecision.DENIED


def test_github_pull_request_creation_is_authorized_as_write() -> None:
    from agent_platform.tools.application.services.tool_gateway import ToolGateway

    gateway = object.__new__(ToolGateway)
    action, target = gateway._extract_authorized_operation(
        "github.pull_request.create",
        {"repository": "acme/billing-service"},
    )

    assert action == "write"
    assert target == "acme/billing-service"


@pytest.mark.asyncio
async def test_empty_resource_scope_is_denied_by_default() -> None:
    tenant_id = uuid4()
    agent_id = uuid4()
    grant = ToolGrant(
        id=uuid4(),
        tenant_id=tenant_id,
        tool_identifier="github.pull_request.create",
        tool_version="1.0",
        subject_type=ToolGrantSubject.AGENT,
        subject_id=agent_id,
        allowed_actions=("write",),
        resource_scopes=(),
        granted_by=uuid4(),
        active=True,
    )
    tool = type(
        "Tool",
        (),
        {
            "active": True,
            "identifier": "github.pull_request.create",
            "version": "1.0",
        },
    )()

    decision = await SimpleToolAuthorization([grant]).authorize(
        tenant_id=tenant_id,
        agent_id=agent_id,
        agent_version_id=uuid4(),
        principal_id=uuid4(),
        tool=tool,
        action="write",
        target="acme/billing-service",
    )

    assert decision == ToolAuthorizationDecision.DENIED
