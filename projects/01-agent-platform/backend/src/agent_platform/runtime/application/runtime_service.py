from agent_platform.runtime.application.ports import RuntimeAdapter
from agent_platform.runtime.domain.contracts import (
    RuntimeRequest,
    RuntimeResult,
)


class RuntimeService:
    def __init__(self, adapter: RuntimeAdapter) -> None:
        self._adapter = adapter

    async def execute(self, request: RuntimeRequest) -> RuntimeResult:
        return await self._adapter.execute(request)
