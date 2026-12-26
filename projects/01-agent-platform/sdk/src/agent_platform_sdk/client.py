from agent_platform_sdk.auth import TokenProvider
from agent_platform_sdk.config import AgentPlatformConfig
from agent_platform_sdk.resources.agents import AgentResource
from agent_platform_sdk.resources.executions import ExecutionResource
from agent_platform_sdk.transport.http import HttpTransport


class AgentPlatformClient:
    def __init__(
        self,
        config: AgentPlatformConfig,
        token_provider: TokenProvider,
    ) -> None:
        self._transport = HttpTransport(config, token_provider)
        self.agents = AgentResource(self._transport)
        self.executions = ExecutionResource(self._transport)

    async def close(self) -> None:
        await self._transport.close()

    async def __aenter__(self) -> "AgentPlatformClient":
        return self

    async def __aexit__(self, exc_type, exc, traceback) -> None:
        await self.close()
