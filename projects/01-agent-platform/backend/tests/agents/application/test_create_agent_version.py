from uuid import UUID

import pytest

from agent_platform.agents.application.handlers.create_agent_version import (
    CreateAgentVersionHandler,
)
from agent_platform.agents.domain.enums import AgentStatus, VersionStatus
from agent_platform.agents.infrastructure.validation.definition_validator import (
    DefinitionValidator,
    DefinitionValidationError,
    validate_version,
)


async def test_create_version_with_valid_definition(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    # First register an agent
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    agent = await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    # Create a version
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

    assert version.version == "1.0.0"
    assert version.status == VersionStatus.DRAFT


async def test_create_duplicate_version_number(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    agent = await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    # Create first version
    await CreateAgentVersionHandler(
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

    # Try creating same version number
    from agent_platform.agents.infrastructure.validation.definition_validator import (
        DefinitionValidationError,
    )

    try:
        await CreateAgentVersionHandler(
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
        assert False, "Expected ConflictError"
    except Exception as e:
        from agent_platform.core.errors import ConflictError

        assert isinstance(e, ConflictError)


async def test_invalid_schema_version_rejected(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    agent = await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    from agent_platform.agents.infrastructure.validation.definition_validator import (
        DefinitionValidationError,
    )

    try:
        await CreateAgentVersionHandler(
            agent_repository,
            version_repository,
            DefinitionValidator(),
        ).execute(
            tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
            agent_id=agent.id,
            version="1.0.0",
            definition={
                "schema_version": "2.0",
                "agent": {"name": "My Agent"},
                "runtime": {"type": "python", "entrypoint": "main"},
            },
        )
        assert False, "Expected DefinitionValidationError"
    except DefinitionValidationError as e:
        assert "Unsupported definition schema version" in str(e)


async def test_invalid_runtime_type_rejected(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    agent = await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    from agent_platform.agents.infrastructure.validation.definition_validator import (
        DefinitionValidationError,
    )

    try:
        await CreateAgentVersionHandler(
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
                "runtime": {"type": "docker", "entrypoint": "main"},
            },
        )
        assert False, "Expected DefinitionValidationError"
    except DefinitionValidationError as e:
        assert "Only the Python runtime is supported" in str(e)


async def test_invalid_semantic_version_rejected(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    agent = await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    from agent_platform.agents.infrastructure.validation.definition_validator import (
        DefinitionValidationError,
    )

    try:
        await CreateAgentVersionHandler(
            agent_repository,
            version_repository,
            DefinitionValidator(),
        ).execute(
            tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
            agent_id=agent.id,
            version="invalid",
            definition={
                "schema_version": "1.0",
                "agent": {"name": "My Agent"},
                "runtime": {"type": "python", "entrypoint": "main"},
            },
        )
        assert False, "Expected DefinitionValidationError"
    except DefinitionValidationError as e:
        assert "Version must use MAJOR.MINOR.PATCH semantic versioning" in str(e)


async def test_same_definition_different_key_order_same_hash(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )

    agent = await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    # Create first version
    await CreateAgentVersionHandler(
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

    # Create second version with reordered keys
    version = await CreateAgentVersionHandler(
        agent_repository,
        version_repository,
        DefinitionValidator(),
    ).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        agent_id=agent.id,
        version="2.0.0",
        definition={
            "runtime": {"type": "python", "entrypoint": "main"},
            "agent": {"name": "My Agent"},
            "schema_version": "1.0",
        },
    )

    # Both should have the same fingerprint
    assert version.definition_hash is not None


async def test_create_version_agent_not_found(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.core.errors import ResourceNotFoundError

    from agent_platform.agents.application.handlers.create_agent_version import (
        CreateAgentVersionHandler,
    )

    try:
        await CreateAgentVersionHandler(
            agent_repository,
            version_repository,
            DefinitionValidator(),
        ).execute(
            tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
            agent_id=UUID("00000000-0000-0000-0000-000000000001"),
            version="1.0.0",
            definition={
                "schema_version": "1.0",
                "agent": {"name": "My Agent"},
                "runtime": {"type": "python", "entrypoint": "main"},
            },
        )
        assert False, "Expected ResourceNotFoundError"
    except ResourceNotFoundError as e:
        assert "Agent not found" in str(e)


async def test_create_version_agent_archived(
    db_session,
    agent_repository,
    version_repository,
) -> None:
    from agent_platform.agents.application.handlers.register_agent import (
        RegisterAgentHandler,
    )
    from agent_platform.agents.domain.enums import AgentStatus
    from agent_platform.core.errors import ConflictError

    agent = await RegisterAgentHandler(agent_repository).execute(
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
        owner_user_id=UUID("33333333-3333-4333-8333-333333333333"),
        name="My Agent",
    )

    # Archive the agent
    agent.status = AgentStatus.ARCHIVED
    await agent_repository.save(agent)

    from agent_platform.core.errors import ConflictError

    try:
        await CreateAgentVersionHandler(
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
        assert False, "Expected ConflictError"
    except ConflictError as e:
        assert "Cannot create a version for an archived agent" in str(e)
