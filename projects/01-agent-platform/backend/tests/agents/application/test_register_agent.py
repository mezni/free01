from uuid import UUID

import pytest

from agent_platform.agents.application.handlers.register_agent import (
    RegisterAgentHandler,
)
from agent_platform.agents.infrastructure.persistence.models import AgentModel
from agent_platform.core.errors import ConflictError


async def test_register_valid_agent(db_session, agent_repository) -> None:
    agent = await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    assert agent.name == "My Agent"
    assert agent.slug == "my-agent"
    assert agent.status == "draft"


async def test_register_duplicate_slug_same_tenant(db_session, agent_repository) -> None:
    # Register first agent
    await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )
    await db_session.commit()

    # Try registering second agent with same name (same slug)
    with pytest.raises(ConflictError, match="An agent with this name already exists"):
        await RegisterAgentHandler(agent_repository).execute(
            tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
            owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
            name="My Agent",
        )


async def test_register_same_slug_different_tenant_allowed(db_session, agent_repository) -> None:
    # Register in tenant A
    await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    # Register same name in tenant B - should be allowed (different slug space per tenant)
    agent = await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("22222222-2222-4222-8222-222222222222"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    assert agent.slug == "my-agent"
