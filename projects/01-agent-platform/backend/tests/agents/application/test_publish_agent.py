from uuid import UUID

import pytest

from agent_platform.agents.application.handlers.register_agent import (
    RegisterAgentHandler,
)
from agent_platform.agents.application.handlers.create_agent_version import (
    CreateAgentVersionHandler,
)
from agent_platform.agents.application.handlers.publish_agent import PublishAgentHandler
from agent_platform.agents.infrastructure.validation.definition_validator import (
    DefinitionValidator,
)
from agent_platform.agents.infrastructure.persistence.models import AgentModel
from agent_platform.agents.domain.enums import AgentStatus, VersionStatus
from agent_platform.core.errors import ConflictError, ResourceNotFoundError


async def test_publish_draft_version(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    # Create agent using ORM model
    agent = AgentModel(
        id=UUID("33333333-3333-4333-8333-333333333333"),
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
        slug="my-agent",
        description="A test agent",
        status="draft",
    )
    db_session.add(agent)
    await db_session.flush()

    # Create a draft version
    version = await CreateAgentVersionHandler(
        agent_repository,
        version_repository,
        DefinitionValidator(),
    ).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        agent_id=agent.id,
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "My Agent"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
    )

    # Publish it
    await PublishAgentHandler(agent_repository, version_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        agent_id=agent.id,
        version_id=version.id,
    )

    # Fetch fresh agent from repository
    fresh_agent = await agent_repository.get_by_id(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        agent_id=agent.id,
    )

    # Agent should now be published
    assert fresh_agent.status == AgentStatus.PUBLISHED.value
    assert fresh_agent.published_version_id == version.id


async def test_publish_another_agent_version_raises(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    # Create two agents using ORM model
    agent1 = AgentModel(
        id=UUID("33333333-3333-4333-8333-333333333333"),
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="Agent 1",
        slug="agent-1",
        description="Agent 1",
        status="draft",
    )
    agent2 = AgentModel(
        id=UUID("44444444-4444-4444-8444-444444444444"),
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="Agent 2",
        slug="agent-2",
        description="Agent 2",
        status="draft",
    )
    db_session.add(agent1)
    db_session.add(agent2)
    await db_session.flush()

    # Create a version for agent1
    version = await CreateAgentVersionHandler(
        agent_repository,
        version_repository,
        DefinitionValidator(),
    ).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        agent_id=agent1.id,
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "Agent 1"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
    )

    # Try publishing agent2's version - should fail because version doesn't belong to agent2
    with pytest.raises(ResourceNotFoundError, match="Agent version not found"):
        await PublishAgentHandler(agent_repository, version_repository).execute(
            tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
            agent_id=agent2.id,
            version_id=version.id,
        )


async def test_publish_already_published_version_raises(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    # Create agent using ORM model
    agent = AgentModel(
        id=UUID("33333333-3333-4333-8333-333333333333"),
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
        slug="my-agent",
        description="A test agent",
        status="draft",
    )
    db_session.add(agent)
    await db_session.flush()

    # Create and publish a version
    version = await CreateAgentVersionHandler(
        agent_repository,
        version_repository,
        DefinitionValidator(),
    ).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        agent_id=agent.id,
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "My Agent"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
    )

    # Publish first time
    await PublishAgentHandler(agent_repository, version_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        agent_id=agent.id,
        version_id=version.id,
    )

    # Fetch fresh agent from repository
    fresh_agent = await agent_repository.get_by_id(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        agent_id=agent.id,
    )

    # Try publishing again - should fail because agent is already published
    with pytest.raises(ConflictError, match="Only draft versions can be published"):
        await PublishAgentHandler(agent_repository, version_repository).execute(
            tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
            agent_id=agent.id,
            version_id=version.id,
        )
