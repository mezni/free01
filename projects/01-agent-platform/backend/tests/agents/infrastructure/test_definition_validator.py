import pytest

from agent_platform.agents.infrastructure.validation.definition_validator import (
    DefinitionValidator,
    DefinitionValidationError,
    validate_version,
)


def test_validate_missing_schema_version() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Missing required definition fields"):
        validator.validate({"agent": {}, "runtime": {"type": "python", "entrypoint": "main"}})


def test_validate_missing_agent_field() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Missing required definition fields"):
        validator.validate({"runtime": {"type": "python", "entrypoint": "main"}})


def test_validate_missing_runtime_field() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Missing required definition fields"):
        validator.validate({"schema_version": "1.0", "agent": {"name": "test"}})


def test_validate_unsupported_schema_version() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Unsupported definition schema version"):
        validator.validate(
            {
                "schema_version": "2.0",
                "agent": {"name": "test"},
                "runtime": {"type": "python", "entrypoint": "main"},
            }
        )


def test_validate_agent_name_required() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Agent name is required"):
        validator.validate(
            {
                "schema_version": "1.0",
                "agent": {"name": ""},
                "runtime": {"type": "python", "entrypoint": "main"},
            }
        )


def test_validate_agent_name_whitespace_only() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Agent name is required"):
        validator.validate(
            {
                "schema_version": "1.0",
                "agent": {"name": "   "},
                "runtime": {"type": "python", "entrypoint": "main"},
            }
        )


def test_validate_runtime_type_python_required() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Only the Python runtime is supported"):
        validator.validate(
            {
                "schema_version": "1.0",
                "agent": {"name": "test"},
                "runtime": {"type": "docker", "entrypoint": "main"},
            }
        )


def test_validate_runtime_entrypoint_required() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Runtime entrypoint is required"):
        validator.validate(
            {
                "schema_version": "1.0",
                "agent": {"name": "test"},
                "runtime": {"type": "python"},
            }
        )


def test_validate_runtime_entrypoint_whitespace_only() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Runtime entrypoint is required"):
        validator.validate(
            {
                "schema_version": "1.0",
                "agent": {"name": "test"},
                "runtime": {"type": "python", "entrypoint": "   "},
            }
        )


def test_validate_tools_must_be_list() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Tools must be a list"):
        validator.validate(
            {
                "schema_version": "1.0",
                "agent": {"name": "test"},
                "runtime": {"type": "python", "entrypoint": "main"},
                "tools": "not-a-list",
            }
        )


def test_validate_tool_missing_name() -> None:
    validator = DefinitionValidator()
    with pytest.raises(DefinitionValidationError, match="Each tool requires a name"):
        validator.validate(
            {
                "schema_version": "1.0",
                "agent": {"name": "test"},
                "runtime": {"type": "python", "entrypoint": "main"},
                "tools": [{"not_name": "value"}],
            }
        )


def test_validate_valid_definition_passes() -> None:
    validator = DefinitionValidator()
    validator.validate(
        {
            "schema_version": "1.0",
            "agent": {"name": "test", "description": "A test agent"},
            "runtime": {"type": "python", "entrypoint": "main"},
            "tools": [{"name": "tool1"}, {"name": "tool2"}],
        }
    )


def test_validate_version_pattern() -> None:
    assert validate_version("1.0.0") == "1.0.0"
    assert validate_version("0.1.0") == "0.1.0"
    assert validate_version("10.20.30") == "10.20.30"

    with pytest.raises(ValueError, match="Version must use MAJOR.MINOR.PATCH semantic versioning"):
        validate_version("1.0")

    with pytest.raises(ValueError, match="Version must use MAJOR.MINOR.PATCH semantic versioning"):
        validate_version("1.0.0.1")

    with pytest.raises(ValueError, match="Version must use MAJOR.MINOR.PATCH semantic versioning"):
        validate_version("not-a-version")


def test_fingerprint_same_content_different_order() -> None:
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


def test_fingerprint_different_content_diff_hash() -> None:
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


def test_fingerprint_with_tools() -> None:
    from agent_platform.agents.infrastructure.validation.definition_validator import (
        DefinitionValidator,
    )

    v = DefinitionValidator()
    def1 = {
        "schema_version": "1.0",
        "agent": {"name": "test"},
        "runtime": {"type": "python", "entrypoint": "main"},
        "tools": [{"name": "tool1"}],
    }
    def2 = {
        "schema_version": "1.0",
        "agent": {"name": "test"},
        "runtime": {"type": "python", "entrypoint": "main"},
        "tools": [{"name": "tool1"}],
    }

    h1 = v.fingerprint(def1)
    h2 = v.fingerprint(def2)

    assert h1 == h2
