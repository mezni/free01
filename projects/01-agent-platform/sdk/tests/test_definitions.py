import pytest
from pydantic import ValidationError

from agent_platform_sdk import AgentBuilder


def test_build_valid_agent_definition():
    definition = (
        AgentBuilder("billing-assistant", "Billing support")
        .runtime("billing_agent:create_agent")
        .require_tool("github.pull_request.read")
        .build()
    )

    payload = definition.to_platform_payload()

    assert payload["schema_version"] == "1.0"
    assert payload["agent"]["name"] == "billing-assistant"
    assert payload["runtime"]["entrypoint"] == "billing_agent:create_agent"
    assert payload["tools"][0]["name"] == "github.pull_request.read"


def test_runtime_is_required():
    builder = AgentBuilder("billing-assistant")

    with pytest.raises(ValueError, match="entrypoint"):
        builder.build()


def test_invalid_entrypoint_is_rejected():
    with pytest.raises(ValidationError):
        AgentBuilder("billing-assistant").runtime("invalid-entrypoint")


def test_duplicate_tool_requirements_are_rejected():
    builder = (
        AgentBuilder("billing-assistant")
        .runtime("billing_agent:create_agent")
        .require_tool("github.pull_request.read")
        .require_tool("github.pull_request.read")
    )

    with pytest.raises(ValueError, match="Duplicate"):
        builder.build()


def test_definition_is_immutable():
    definition = AgentBuilder("billing-assistant").runtime("billing_agent:create_agent").build()

    with pytest.raises(ValidationError):
        definition.schema_version = "2.0"
