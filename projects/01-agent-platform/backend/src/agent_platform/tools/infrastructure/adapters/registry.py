from agent_platform.tools.domain.enums import ToolAdapterKey
from agent_platform.tools.application.ports import (
    ToolAdapterPort,
    ToolAdapterRegistryPort,
)


class ToolAdapterRegistry:
    """Explicit registration of trusted tool adapters.

    A database row cannot install or load executable code.
    Adapters are platform-installed implementations, not Python code supplied by an agent.
    """

    def __init__(self) -> None:
        self._adapters: dict[str, ToolAdapterPort] = {}

    def register(self, adapter_key: str, adapter: ToolAdapterPort) -> None:
        if adapter_key in self._adapters:
            raise ValueError("Adapter already registered")
        self._adapters[adapter_key] = adapter

    def resolve(self, adapter_key: str) -> ToolAdapterPort:
        try:
            return self._adapters[adapter_key]
        except KeyError as exc:
            from agent_platform.tools.application.errors import ToolUnavailableError

            raise ToolUnavailableError() from exc

    def list_registered(self) -> list[str]:
        """List currently registered adapter keys (for diagnostics)."""
        return list(self._adapters.keys())
