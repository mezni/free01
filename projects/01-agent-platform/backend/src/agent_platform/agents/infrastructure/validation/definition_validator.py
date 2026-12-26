import hashlib
import json
import re
from typing import Any


_VERSION_PATTERN = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


class DefinitionValidationError(ValueError):
    pass


class DefinitionValidator:
    REQUIRED_TOP_LEVEL = {"schema_version", "agent", "runtime"}

    def validate(self, definition: dict[str, Any]) -> None:
        if not isinstance(definition, dict):
            raise DefinitionValidationError("Definition must be a JSON object")

        missing = self.REQUIRED_TOP_LEVEL - definition.keys()
        if missing:
            raise DefinitionValidationError(
                f"Missing required definition fields: {', '.join(sorted(missing))}"
            )

        if definition["schema_version"] != "1.0":
            raise DefinitionValidationError("Unsupported definition schema version")

        agent = definition["agent"]
        runtime = definition["runtime"]

        if not isinstance(agent, dict) or not isinstance(runtime, dict):
            raise DefinitionValidationError("Agent and runtime must be objects")

        if not isinstance(agent.get("name"), str) or not agent["name"].strip():
            raise DefinitionValidationError("Agent name is required")

        if runtime.get("type") != "python":
            raise DefinitionValidationError("Only the Python runtime is supported")

        entrypoint = runtime.get("entrypoint")
        if not isinstance(entrypoint, str) or not entrypoint.strip():
            raise DefinitionValidationError("Runtime entrypoint is required")

        tools = definition.get("tools", [])
        if not isinstance(tools, list):
            raise DefinitionValidationError("Tools must be a list")

        for tool in tools:
            if not isinstance(tool, dict) or not isinstance(tool.get("name"), str):
                raise DefinitionValidationError("Each tool requires a name")

    @staticmethod
    def fingerprint(definition: dict[str, Any]) -> str:
        canonical = json.dumps(
            definition,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def validate_version(version: str) -> str:
    if not _VERSION_PATTERN.fullmatch(version):
        raise DefinitionValidationError("Version must use MAJOR.MINOR.PATCH semantic versioning")
    return version
