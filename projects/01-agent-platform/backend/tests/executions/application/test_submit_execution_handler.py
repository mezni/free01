from types import SimpleNamespace
from uuid import uuid4

import pytest

from agent_platform.agents.domain.enums import AgentStatus, VersionStatus
from agent_platform.core.errors import ConflictError, ValidationError
from agent_platform.executions.application.handlers.submit_execution import SubmitExecutionHandler
from agent_platform.executions.domain.enums import ExecutionStatus
from agent_platform.security.principal import Principal


class FakeExecutionRepository:
    def __init__(self) -> None:
        self.items = {}

    async def find_by_idempotency_key(self, tenant_id, requested_by, key):
        return self.items.get((tenant_id, requested_by, key))

    async def add(self, execution):
        if execution.idempotency_key:
            self.items[(execution.tenant_id, execution.requested_by, execution.idempotency_key)] = (
                execution
            )


class FakeOutboxRepository:
    def __init__(self) -> None:
        self.messages = []

    async def add_execution_requested(self, execution):
        self.messages.append(execution.id)


class FakeAccessService:
    async def require_access(self, **kwargs):
        return SimpleNamespace(id=kwargs["agent_id"])


class FakeAgentRepository:
    async def get_by_id(self, **kwargs):
        return SimpleNamespace(status=AgentStatus.PUBLISHED)


class FakeVersionRepository:
    async def get_by_id(self, **kwargs):
        return SimpleNamespace(status=VersionStatus.PUBLISHED)


@pytest.fixture
def handler():
    execution_repo = FakeExecutionRepository()
    outbox_repo = FakeOutboxRepository()
    value = SubmitExecutionHandler(
        execution_repo=execution_repo,
        outbox_repo=outbox_repo,
        agent_access_service=FakeAccessService(),
        agent_repo=FakeAgentRepository(),
        version_repo=FakeVersionRepository(),
    )
    return value, execution_repo, outbox_repo


@pytest.fixture
def principal():
    return Principal(
        user_id=uuid4(),
        tenant_id=uuid4(),
        issuer="https://issuer.example",
        subject="subject-1",
        email="dev@example.com",
        roles=frozenset({"developer"}),
        team_ids=frozenset(),
    )


@pytest.mark.asyncio
async def test_submit_persists_execution_and_outbox(handler, principal):
    service, execution_repo, outbox_repo = handler
    agent_id = uuid4()
    version_id = uuid4()

    execution = await service.handle(
        agent_id=agent_id,
        version_id=version_id,
        input_payload={"action": "review"},
        idempotency_key="request-001",
        principal=principal,
    )

    assert execution.status == ExecutionStatus.QUEUED
    assert execution.request_fingerprint
    assert (
        execution_repo.items[(principal.tenant_id, principal.user_id, "request-001")] is execution
    )
    assert outbox_repo.messages == [execution.id]


@pytest.mark.asyncio
async def test_same_idempotency_key_and_payload_returns_existing(handler, principal):
    service, _execution_repo, _outbox_repo = handler
    args = {
        "agent_id": uuid4(),
        "version_id": uuid4(),
        "input_payload": {"action": "review"},
        "idempotency_key": "same-request",
        "principal": principal,
    }

    first = await service.handle(**args)
    second = await service.handle(**args)

    assert second.id == first.id


@pytest.mark.asyncio
async def test_same_idempotency_key_with_different_payload_conflicts(handler, principal):
    service, _execution_repo, _outbox_repo = handler
    agent_id = uuid4()
    version_id = uuid4()

    await service.handle(
        agent_id=agent_id,
        version_id=version_id,
        input_payload={"action": "review"},
        idempotency_key="same-request",
        principal=principal,
    )

    with pytest.raises(ConflictError):
        await service.handle(
            agent_id=agent_id,
            version_id=version_id,
            input_payload={"action": "publish"},
            idempotency_key="same-request",
            principal=principal,
        )


@pytest.mark.asyncio
async def test_oversized_payload_is_rejected(handler, principal):
    service, _execution_repo, outbox_repo = handler

    with pytest.raises(ValidationError):
        await service.handle(
            agent_id=uuid4(),
            version_id=uuid4(),
            input_payload={"value": "x" * 70_000},
            idempotency_key=None,
            principal=principal,
        )

    assert outbox_repo.messages == []
