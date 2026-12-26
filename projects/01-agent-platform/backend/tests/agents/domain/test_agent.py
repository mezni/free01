from uuid import uuid4

import pytest

from agent_platform.agents.domain.agent import Agent
from agent_platform.agents.domain.enums import AgentStatus


def test_agent_creation() -> None:
    agent = Agent(
        id=uuid4(),
        tenant_id=uuid4(),
        owner_user_id=uuid4(),
        name="test-agent",
        slug="test-agent",
        description="A test agent",
    )

    assert agent.id is not None
    assert agent.tenant_id is not None
    assert agent.owner_user_id is not None
    assert agent.name == "test-agent"
    assert agent.slug == "test-agent"
    assert agent.description == "A test agent"
    assert agent.status == AgentStatus.DRAFT
    assert agent.published_version_id is None


def test_agent_publish() -> None:
    agent = Agent(
        id=uuid4(),
        tenant_id=uuid4(),
        owner_user_id=uuid4(),
        name="test-agent",
        slug="test-agent",
        description="A test agent",
    )

    version_id = uuid4()

    agent.publish(version_id)

    assert agent.published_version_id == version_id
    assert agent.status == AgentStatus.PUBLISHED


def test_agent_publish_archived_raises() -> None:
    agent = Agent(
        id=uuid4(),
        tenant_id=uuid4(),
        owner_user_id=uuid4(),
        name="test-agent",
        slug="test-agent",
        description="A test agent",
    )

    agent.archive()

    with pytest.raises(ValueError, match="Archived agents cannot be published"):
        agent.publish(uuid4())


def test_agent_archive() -> None:
    agent = Agent(
        id=uuid4(),
        tenant_id=uuid4(),
        owner_user_id=uuid4(),
        name="test-agent",
        slug="test-agent",
        description="A test agent",
    )

    agent.archive()

    assert agent.status == AgentStatus.ARCHIVED
    assert agent.published_version_id is None


def test_agent_archive_already_archived() -> None:
    agent = Agent(
        id=uuid4(),
        tenant_id=uuid4(),
        owner_user_id=uuid4(),
        name="test-agent",
        slug="test-agent",
        description="A test agent",
    )
    agent.archive()
    agent.archive()  # should be idempotent

    assert agent.status == AgentStatus.ARCHIVED


def test_agent_rename() -> None:
    agent = Agent(
        id=uuid4(),
        tenant_id=uuid4(),
        owner_user_id=uuid4(),
        name="test-agent",
        slug="test-agent",
        description="old desc",
    )

    agent.rename("new-agent", "new desc")

    assert agent.name == "new-agent"
    assert agent.description == "new desc"


def test_agent_rename_archived_raises() -> None:
    agent = Agent(
        id=uuid4(),
        tenant_id=uuid4(),
        owner_user_id=uuid4(),
        name="test-agent",
        slug="test-agent",
        description="A test agent",
    )
    agent.archive()

    with pytest.raises(ValueError, match="Archived agents cannot be modified"):
        agent.rename("new-agent", "new desc")


def test_agent_rename_empty_name_raises() -> None:
    agent = Agent(
        id=uuid4(),
        tenant_id=uuid4(),
        owner_user_id=uuid4(),
        name="test-agent",
        slug="test-agent",
        description="A test agent",
    )

    with pytest.raises(ValueError, match="Agent name is required"):
        agent.rename("", "desc")
