from dataclasses import FrozenInstanceError, dataclass
from uuid import UUID, uuid4

import pytest

from agent_platform.shared_kernel.domain.aggregate_root import AggregateRoot
from agent_platform.shared_kernel.domain.domain_event import DomainEvent
from agent_platform.shared_kernel.domain.entity import Entity
from agent_platform.shared_kernel.domain.value_object import ValueObject


@dataclass(eq=False, slots=True)
class Customer(Entity[UUID]):
    name: str


@dataclass(frozen=True, slots=True)
class EmailAddress(ValueObject):
    value: str


@dataclass(frozen=True, slots=True)
class CustomerCreated(DomainEvent):
    customer_id: UUID


@dataclass(eq=False, slots=True)
class CustomerAggregate(AggregateRoot[UUID]):
    name: str

    def create(self) -> None:
        self.record_event(CustomerCreated(customer_id=self.id))


def test_entities_are_equal_when_type_and_id_match() -> None:
    entity_id = uuid4()

    first = Customer(id=entity_id, name="Alice")
    second = Customer(id=entity_id, name="Bob")

    assert first == second


def test_entities_of_different_types_are_not_equal() -> None:
    entity_id = uuid4()

    customer = Customer(id=entity_id, name="Alice")
    other = CustomerAggregate(id=entity_id, name="Alice")

    assert customer != other


def test_entity_hash_is_based_on_type_and_id() -> None:
    entity_id = uuid4()

    first = Customer(id=entity_id, name="Alice")
    second = Customer(id=entity_id, name="Bob")

    assert hash(first) == hash(second)


def test_value_object_is_immutable() -> None:
    email = EmailAddress(value="alice@example.com")

    with pytest.raises(FrozenInstanceError):
        email.value = "bob@example.com"  # type: ignore[misc]


def test_value_objects_use_value_equality() -> None:
    first = EmailAddress(value="alice@example.com")
    second = EmailAddress(value="alice@example.com")

    assert first == second


def test_aggregate_root_records_domain_events() -> None:
    aggregate = CustomerAggregate(id=uuid4(), name="Alice")

    aggregate.create()

    events = aggregate.pull_domain_events()

    assert len(events) == 1
    assert isinstance(events[0], CustomerCreated)


def test_pulling_domain_events_clears_event_collection() -> None:
    aggregate = CustomerAggregate(id=uuid4(), name="Alice")
    aggregate.create()

    first_pull = aggregate.pull_domain_events()
    second_pull = aggregate.pull_domain_events()

    assert len(first_pull) == 1
    assert second_pull == []


def test_domain_event_has_identity_and_timestamp() -> None:
    event = CustomerCreated(customer_id=uuid4())

    assert isinstance(event.event_id, UUID)
    assert event.occurred_at.tzinfo is not None
    assert event.event_type == "CustomerCreated"
