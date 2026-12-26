import asyncio
from collections.abc import Callable
from typing import Any

from agent_platform.runtime.domain.contracts import (
    RuntimeRequest,
    RuntimeResult,
)
from agent_platform.runtime.domain.errors import (
    RuntimeConfigurationError,
    RuntimeTimeoutError,
)
from agent_platform.runtime.infrastructure.python.registry import (
    TrustedAgentRegistry,
)


class PythonRuntimeAdapter:
    def __init__(
        self,
        registry: TrustedAgentRegistry,
        implementation_resolver: Callable[[RuntimeRequest], str],
        timeout_seconds: float = 60.0,
    ) -> None:
        self._registry = registry
        self._implementation_resolver = implementation_resolver
        self._timeout_seconds = timeout_seconds

    async def execute(self, request: RuntimeRequest) -> RuntimeResult:
        implementation_key = self._implementation_resolver(request)

        try:
            handler = self._registry.resolve(implementation_key)
        except KeyError as exc:
            raise RuntimeConfigurationError("No trusted implementation is configured") from exc

        try:
            result = await asyncio.wait_for(
                handler(request.context, request.input_payload),
                timeout=self._timeout_seconds,
            )
        except TimeoutError as exc:
            raise RuntimeTimeoutError("Agent execution timed out") from exc

        if not isinstance(result, RuntimeResult):
            raise RuntimeConfigurationError("Agent handler returned an invalid result")

        return result
