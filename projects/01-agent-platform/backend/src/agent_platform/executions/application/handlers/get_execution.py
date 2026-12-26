from uuid import UUID

from agent_platform.agents.domain.enums import AccessLevel
from agent_platform.core.errors import ResourceNotFoundError
from agent_platform.executions.application.ports import ExecutionRepository
from agent_platform.executions.domain.execution import Execution


class GetExecutionHandler:
    def __init__(self, execution_repo: ExecutionRepository, agent_access_service) -> None:
        self._execution_repo = execution_repo
        self._access_service = agent_access_service

    async def handle(self, execution_id: UUID, principal) -> Execution:
        execution = await self._execution_repo.get_for_tenant(
            execution_id=execution_id,
            tenant_id=principal.tenant_id,
        )
        if execution is None:
            raise ResourceNotFoundError("Execution not found")

        await self._access_service.require_access(
            principal=principal,
            agent_id=execution.agent_id,
            required=AccessLevel.VIEW,
        )
        return execution
