from dataclasses import dataclass
from uuid import UUID

from agent_platform.shared_kernel.domain.aggregate_root import AggregateRoot


@dataclass(eq=False, slots=True)
class Team(AggregateRoot[UUID]):
    tenant_id: UUID
    name: str
    slug: str
    is_active: bool = True
