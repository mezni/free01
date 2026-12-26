from typing import Any, Protocol


class ExecuteTool(Protocol):
    async def invoke(self, context: Any, request: Any) -> Any: ...
