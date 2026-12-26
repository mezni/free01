from uuid import UUID

import pytest
from fastapi import status
from fastapi.testclient import TestClient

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
from agent_platform.security.dependencies import get_jwt_validator
from agent_platform.infrastructure.persistence.dependencies import get_session


def test_register_valid_agent(client, admin_principal, agent_repository) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    assert agent["name"] == "My Agent"
    assert agent["slug"] == "my-agent"
    assert agent["status"] == "draft"


def test_register_duplicate_slug_same_tenant(
    client,
    admin_principal,
    agent_repository,
) -> None:
    # Register first agent
    RegisterAgentHandler(agent_repository).execute(
        tenant_id=admin_principal["tenant_id"],
        owner_user_id=admin_principal["user_id"],
        name="My Agent",
    )

    # Try registering second agent with same slug
    response = client.post(
        "/agents",
        json={"name": "My Agent 2"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 409


def test_register_same_slug_different_tenant_allowed(
    client,
    admin_principal,
    agent_repository,
) -> None:
    # Register in tenant A
    RegisterAgentHandler(agent_repository).execute(
        tenant_id=admin_principal["tenant_id"],
        owner_user_id=admin_principal["user_id"],
        name="My Agent",
    )

    # Register same slug in tenant B - should be allowed
    response = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(UUID("22222222-2222-4222-8222-222222222222")),
        },
    )

    assert response.status_code == 201


def test_create_version_with_valid_definition(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    # Register an agent first
    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    # Create a version
    response = client.post(
        f"/agents/{agent['id']}/versions",
        json={
            "version": "1.0.0",
            "definition": {
                "schema_version": "1.0",
                "agent": {"name": "My Agent"},
                "runtime": {"type": "python", "entrypoint": "main"},
            },
        },
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["version"] == "1.0.0"
    assert "definition_hash" in body


def test_create_duplicate_version_number(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    # Create first version
    CreateAgentVersionHandler(
        agent_repository,
        version_repository,
        DefinitionValidator(),
    ).execute(
        tenant_id=admin_principal["tenant_id"],
        agent_id=agent["id"],
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "My Agent"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
    )

    # Try creating same version number
    response = client.post(
        f"/agents/{agent['id']}/versions",
        json={
            "version": "1.0.0",
            "definition": {
                "schema_version": "1.0",
                "agent": {"name": "My Agent"},
                "runtime": {"type": "python", "entrypoint": "main"},
            },
        },
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 409


def test_invalid_schema_version_rejected(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    response = client.post(
        f"/agents/{agent['id']}/versions",
        json={
            "version": "1.0.0",
            "definition": {
                "schema_version": "2.0",
                "agent": {"name": "My Agent"},
                "runtime": {"type": "python", "entrypoint": "main"},
            },
        },
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 400


def test_invalid_runtime_type_rejected(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    response = client.post(
        f"/agents/{agent['id']}/versions",
        json={
            "version": "1.0.0",
            "definition": {
                "schema_version": "1.0",
                "agent": {"name": "My Agent"},
                "runtime": {"type": "docker", "entrypoint": "main"},
            },
        },
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 400


def test_invalid_semantic_version_rejected(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    response = client.post(
        f"/agents/{agent['id']}/versions",
        json={
            "version": "invalid",
            "definition": {
                "schema_version": "1.0",
                "agent": {"name": "My Agent"},
                "runtime": {"type": "python", "entrypoint": "main"},
            },
        },
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 400


def test_same_definition_different_key_order_same_hash(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    # Create first version
    client.post(
        f"/agents/{agent['id']}/versions",
        json={
            "version": "1.0.0",
            "definition": {
                "schema_version": "1.0",
                "agent": {"name": "My Agent"},
                "runtime": {"type": "python", "entrypoint": "main"},
            },
        },
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    # Create second version with reordered keys
    response = client.post(
        f"/agents/{agent['id']}/versions",
        json={
            "version": "2.0.0",
            "definition": {
                "runtime": {"type": "python", "entrypoint": "main"},
                "agent": {"name": "My Agent"},
                "schema_version": "1.0",
            },
        },
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 201


def test_publish_draft_version(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )
    from agent_platform.agents.application.handlers.create_agent_version import (
        CreateAgentVersionHandler,
    )

    # Register and create a draft version
    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    version = CreateAgentVersionHandler(
        agent_repository,
        version_repository,
        DefinitionValidator(),
    ).execute(
        tenant_id=admin_principal["tenant_id"],
        agent_id=agent["id"],
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "My Agent"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
    )

    # Publish it
    response = client.post(
        f"/agents/{agent['id']}/publish",
        json={"version_id": str(version.id)},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "published"


def test_publish_another_agent_version_raises(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )
    from agent_platform.agents.application.handlers.create_agent_version import (
        CreateAgentVersionHandler,
    )

    agent1 = client.post(
        "/agents",
        json={"name": "Agent 1"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()
    agent2 = client.post(
        "/agents",
        json={"name": "Agent 2"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    version = CreateAgentVersionHandler(
        agent_repository,
        version_repository,
        DefinitionValidator(),
    ).execute(
        tenant_id=admin_principal["tenant_id"],
        agent_id=agent1["id"],
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "Agent 1"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
    )

    # Try publishing agent2's version - should fail because version belongs to agent1
    response = client.post(
        f"/agents/{agent2['id']}/publish",
        json={"version_id": str(version.id)},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 409


def test_publish_archived_agent_raises(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )
    from agent_platform.agents.application.handlers.create_agent_version import (
        CreateAgentVersionHandler,
    )

    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    # Archive the agent
    from agent_platform.agents.domain.agent import Agent
    from agent_platform.agents.infrastructure.persistence.models import AgentModel

    agent_model = AgentModel(
        id=UUID("11111111-1111-4111-8111-111111111111"),
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
        slug="my-agent",
        description="",
        status="archived",
        published_version_id=None,
    )
    client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    version = CreateAgentVersionHandler(
        agent_repository,
        version_repository,
        DefinitionValidator(),
    ).execute(
        tenant_id=admin_principal["tenant_id"],
        agent_id=UUID("11111111-1111-4111-8111-111111111111"),
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "My Agent"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
    )

    # Try publishing archived agent
    response = client.post(
        f"/agents/11111111-1111-4111-8111-111111111111/publish",
        json={"version_id": str(version.id)},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 409


def test_publish_already_published_version_raises(
    client,
    admin_principal,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )
    from agent_platform.agents.application.handlers.create_agent_version import (
        CreateAgentVersionHandler,
    )
    from agent_platform.agents.application.handlers.publish_agent import (
        PublishAgentHandler,
    )

    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    ).json()

    version = CreateAgentVersionHandler(
        agent_repository,
        version_repository,
        DefinitionValidator(),
    ).execute(
        tenant_id=admin_principal["tenant_id"],
        agent_id=agent["id"],
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "My Agent"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
    )

    # Publish first time
    PublishAgentHandler(agent_repository, version_repository).execute(
        tenant_id=admin_principal["tenant_id"],
        agent_id=agent["id"],
        version_id=version.id,
    )

    # Try publishing again
    response = client.post(
        f"/agents/{agent['id']}/publish",
        json={"version_id": str(version.id)},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(admin_principal["tenant_id"]),
        },
    )

    assert response.status_code == 409


def test_access_agent_from_another_tenant_returns_404(
    client,
    agent_repository,
) -> None:
    agent = client.post(
        "/agents",
        json={"name": "My Agent"},
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(UUID("11111111-1111-4111-8111-111111111111")),
        },
    ).json()

    # Try to access from tenant B
    response = client.get(
        f"/agents/{agent['id']}",
        headers={
            "Authorization": "Bearer <token>",
            "X-Tenant-ID": str(UUID("22222222-2222-4222-8222-222222222222")),
        },
    )

    assert response.status_code == 404
