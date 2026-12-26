from collections.abc import Hashable
from typing import Any, Protocol, Self, TypeVar

from agent_platform.shared_kernel.domain.aggregate_root import AggregateRoot


AggregateT = TypeVar(
    "AggregateT",
    bound=AggregateRoot[Any],
)

AggregateId = TypeVar("AggregateId", bound=Hashable)


class Repository(Protocol[AggregateT, AggregateId]):
    async def get_by_id(
        self,
        aggregate_id: AggregateId,
    ) -> AggregateT | None: ...

    async def add(self, aggregate: AggregateT) -> None: ...

    async def remove(self, aggregate: AggregateT) -> None: ...


class UnitOfWork(Protocol):
    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: Any,
    ) -> None: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...
