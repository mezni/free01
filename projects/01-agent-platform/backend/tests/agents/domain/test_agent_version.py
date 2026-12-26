from uuid import uuid4

import pytest

from agent_platform.agents.domain.agent_version import AgentVersion
from agent_platform.agents.domain.enums import VersionStatus


def test_agent_version_creation() -> None:
    version = AgentVersion(
        id=uuid4(),
        agent_id=uuid4(),
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "test"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
        definition_hash="hash",
    )

    assert version.id is not None
    assert version.agent_id is not None
    assert version.version == "1.0.0"
    assert version.definition is not None
    assert version.definition_hash == "hash"
    assert version.status == VersionStatus.DRAFT
    assert version.published_at is None


def test_agent_version_publish() -> None:
    from datetime import UTC, datetime

    version = AgentVersion(
        id=uuid4(),
        agent_id=uuid4(),
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "test"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
        definition_hash="hash",
    )

    version.publish(datetime.now(UTC))

    assert version.status == VersionStatus.PUBLISHED
    assert version.published_at is not None


def test_agent_version_deprecate() -> None:
    from datetime import UTC, datetime

    version = AgentVersion(
        id=uuid4(),
        agent_id=uuid4(),
        version="1.0.0",
        definition={
            "schema_version": "1.0",
            "agent": {"name": "test"},
            "runtime": {"type": "python", "entrypoint": "main"},
        },
        definition_hash="hash",
    )
    version.publish(datetime.now(UTC))

    version.deprecate()

    assert version.status == VersionStatus.DEPRECATED


def test_agent_version_fingerprint_same_content() -> None:
    from agent_platform.agents.infrastructure.validation.definition_validator import (
        DefinitionValidator,
    )

    v = DefinitionValidator()
    def1 = {
        "schema_version": "1.0",
        "agent": {"name": "test"},
        "runtime": {"type": "python", "entrypoint": "main"},
    }
    def2 = {
        "runtime": {"type": "python", "entrypoint": "main"},
        "agent": {"name": "test"},
        "schema_version": "1.0",
    }

    h1 = v.fingerprint(def1)
    h2 = v.fingerprint(def2)

    assert h1 == h2, "Same definition with different JSON key order should have same hash"


def test_agent_version_fingerprint_diff_content() -> None:
    from agent_platform.agents.infrastructure.validation.definition_validator import (
        DefinitionValidator,
    )

    v = DefinitionValidator()
    def1 = {
        "schema_version": "1.0",
        "agent": {"name": "test"},
        "runtime": {"type": "python", "entrypoint": "main"},
    }
    def2 = {
        "schema_version": "1.0",
        "agent": {"name": "other"},
        "runtime": {"type": "python", "entrypoint": "main"},
    }

    h1 = v.fingerprint(def1)
    h2 = v.fingerprint(def2)

    assert h1 != h2, "Different definitions should have different hashes"


def test_agent_version_semantic_version_re() -> None:
    from agent_platform.agents.infrastructure.validation.definition_validator import (
        validate_version,
    )

    assert validate_version("1.0.0") == "1.0.0"
    assert validate_version("0.1.0") == "0.1.0"
    assert validate_version("10.20.30") == "10.20.30"

    with pytest.raises(ValueError):
        validate_version("1.0")

    with pytest.raises(ValueError):
        validate_version("1.0.0.1")

    with pytest.raises(ValueError):
        validate_version("not-a-version")
