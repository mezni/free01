from typing import Protocol
from uuid import UUID

from agent_platform.executions.domain.execution import Execution
from agent_platform.shared_kernel.application.contracts import CurrentPrincipal


class ExecutionRepository(Protocol):
    async def get(self, execution_id: UUID) -> Execution | None: ...
    async def get_for_tenant(self, *, execution_id: UUID, tenant_id: UUID) -> Execution | None: ...
    async def update(self, execution: Execution) -> None: ...

    async def find_by_idempotency_key(
        self,
        tenant_id: UUID,
        requested_by: UUID,
        key: str,
    ) -> Execution | None: ...

    async def add(self, execution: Execution) -> None: ...


class OutboxRepository(Protocol):
    async def add_execution_requested(
        self,
        execution: Execution,
    ) -> None: ...


class ExecutionUnitOfWork(Protocol):
    executions: ExecutionRepository
    outbox: OutboxRepository

    async def __aenter__(self): ...
    async def __aexit__(self, exc_type, exc, tb): ...
    async def commit(self) -> None: ...
