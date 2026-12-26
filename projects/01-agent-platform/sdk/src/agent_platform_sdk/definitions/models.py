from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RuntimeDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    type: Literal["python"] = "python"
    entrypoint: str = Field(min_length=3, max_length=255)

    @field_validator("entrypoint")
    @classmethod
    def validate_entrypoint(cls, value: str) -> str:
        module, separator, function = value.partition(":")
        if not separator or not module or not function:
            raise ValueError("Entrypoint must use module:function format")
        if any(not part.isidentifier() for part in module.split(".")):
            raise ValueError("Invalid Python module path")
        if not function.isidentifier():
            raise ValueError("Invalid Python function name")
        return value


class ToolRequirement(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(min_length=1, max_length=255)
    required: bool = True


class HookDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    before_execution: tuple[str, ...] = ()
    after_execution: tuple[str, ...] = ()


class ModelDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    provider: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=150)
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)


class SecurityDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    required_permissions: tuple[str, ...] = ()
    secret_references: tuple[str, ...] = ()


class AgentMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(min_length=2, max_length=255)
    description: str = Field(default="", max_length=4000)


class AgentDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal["1.0"] = "1.0"
    agent: AgentMetadata
    runtime: RuntimeDefinition
    model: ModelDefinition | None = None
    tools: tuple[ToolRequirement, ...] = ()
    hooks: HookDefinition = Field(default_factory=HookDefinition)
    security: SecurityDefinition = Field(default_factory=SecurityDefinition)

    def to_platform_payload(self) -> dict[str, Any]:
        return self.model_dump(mode="json", exclude_none=True)
