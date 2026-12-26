from agent_platform_sdk.definitions.models import (
    AgentDefinition,
    AgentMetadata,
    HookDefinition,
    ModelDefinition,
    RuntimeDefinition,
    SecurityDefinition,
    ToolRequirement,
)


class AgentBuilder:
    def __init__(self, name: str, description: str = "") -> None:
        self._agent = AgentMetadata(name=name, description=description)
        self._runtime: RuntimeDefinition | None = None
        self._model: ModelDefinition | None = None
        self._tools: list[ToolRequirement] = []
        self._hooks = HookDefinition()
        self._security = SecurityDefinition()

    def runtime(self, entrypoint: str) -> "AgentBuilder":
        self._runtime = RuntimeDefinition(entrypoint=entrypoint)
        return self

    def model(
        self,
        provider: str,
        model: str,
        temperature: float = 0.0,
    ) -> "AgentBuilder":
        self._model = ModelDefinition(
            provider=provider,
            model=model,
            temperature=temperature,
        )
        return self

    def require_tool(
        self,
        name: str,
        required: bool = True,
    ) -> "AgentBuilder":
        self._tools.append(ToolRequirement(name=name, required=required))
        return self

    def hooks(
        self,
        *,
        before_execution: tuple[str, ...] = (),
        after_execution: tuple[str, ...] = (),
    ) -> "AgentBuilder":
        self._hooks = HookDefinition(
            before_execution=before_execution,
            after_execution=after_execution,
        )
        return self

    def security(
        self,
        *,
        required_permissions: tuple[str, ...] = (),
        secret_references: tuple[str, ...] = (),
    ) -> "AgentBuilder":
        self._security = SecurityDefinition(
            required_permissions=required_permissions,
            secret_references=secret_references,
        )
        return self

    def build(self) -> AgentDefinition:
        if self._runtime is None:
            raise ValueError("A Python runtime entrypoint is required")

        tool_names = [tool.name for tool in self._tools]
        if len(tool_names) != len(set(tool_names)):
            raise ValueError("Duplicate tool requirements are not allowed")

        return AgentDefinition(
            agent=self._agent,
            runtime=self._runtime,
            model=self._model,
            tools=tuple(self._tools),
            hooks=self._hooks,
            security=self._security,
        )
