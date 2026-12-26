from uuid import UUID
from typing import Protocol

from agent_platform.hooks.domain.contracts import HookRequest, HookResult


class HookHandler(Protocol):
    async def __call__(self, request: HookRequest) -> HookResult: ...


class HookRegistryPort(Protocol):
    def resolve(self, identifier: str, version: str) -> HookHandler: ...


class HookBindingRepository(Protocol):
    async def get_bindings(
        self,
        *,
        tenant_id,
        agent_id,
        agent_version_id,
        hook_point,
    ) -> list: ...


class HookAuthorizationPort(Protocol):
    async def authorize(
        self,
        *,
        tenant_id,
        agent_id,
        agent_version_id,
        hook_identifier,
        hook_version,
    ) -> bool: ...


class HookEventWriter(Protocol):
    async def record_started(
        self,
        execution_id: UUID,
        hook_identifier: str,
        hook_version: str,
        hook_point: str,
        tenant_id: UUID,
    ) -> None: ...

    async def record_completed(
        self,
        execution_id: UUID,
        hook_identifier: str,
        hook_version: str,
        hook_point: str,
        outcome: str,
        tenant_id: UUID,
    ) -> None: ...

    async def record_failed(
        self,
        execution_id: UUID,
        hook_identifier: str,
        hook_version: str,
        hook_point: str,
        error_code: str,
        tenant_id: UUID,
    ) -> None: ...

    async def record_rejected(
        self,
        execution_id: UUID,
        hook_identifier: str,
        hook_version: str,
        hook_point: str,
        rejection_code: str,
        tenant_id: UUID,
    ) -> None: ...

    async def record_authorization_denied(
        self,
        execution_id: UUID,
        hook_identifier: str,
        hook_version: str,
        hook_point: str,
        tenant_id: UUID,
    ) -> None: ...
