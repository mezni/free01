from typing import Protocol

from agent_platform.runtime.domain.contracts import (
    RuntimeRequest,
    RuntimeResult,
)


class RuntimeAdapter(Protocol):
    async def execute(self, request: RuntimeRequest) -> RuntimeResult: ...
