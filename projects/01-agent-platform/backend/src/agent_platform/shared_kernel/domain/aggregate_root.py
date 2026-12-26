from collections.abc import Hashable
from dataclasses import dataclass, field
from typing import Generic, TypeVar

from agent_platform.shared_kernel.domain.domain_event import DomainEvent
from agent_platform.shared_kernel.domain.entity import Entity

AggregateId = TypeVar("AggregateId", bound=Hashable)


@dataclass(eq=False, slots=True)
class AggregateRoot(Entity[AggregateId], Generic[AggregateId]):
    _domain_events: list[DomainEvent] = field(
        default_factory=list,
        init=False,
        repr=False,
    )

    def record_event(self, event: DomainEvent) -> None:
        self._domain_events.append(event)

    def pull_domain_events(self) -> list[DomainEvent]:
        events = list(self._domain_events)
        self._domain_events.clear()
        return events
