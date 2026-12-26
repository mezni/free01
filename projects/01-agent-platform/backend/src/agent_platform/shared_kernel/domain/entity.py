from dataclasses import dataclass
from typing import Generic, TypeVar
from collections.abc import Hashable

EntityId = TypeVar("EntityId", bound=Hashable)


@dataclass(eq=False, slots=True)
class Entity(Generic[EntityId]):
    id: EntityId

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Entity):
            return NotImplemented

        return type(self) is type(other) and self.id == other.id

    def __hash__(self) -> int:
        return hash((type(self), self.id))
