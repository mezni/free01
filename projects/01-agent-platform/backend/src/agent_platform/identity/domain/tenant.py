from dataclasses import dataclass
from uuid import UUID

from agent_platform.shared_kernel.domain.aggregate_root import AggregateRoot


@dataclass(eq=False, slots=True)
class Tenant(AggregateRoot[UUID]):
    name: str
    slug: str
    is_active: bool = True
