from dataclasses import dataclass
from uuid import UUID

from agent_platform.shared_kernel.domain.entity import Entity
from agent_platform.agents.domain.enums import AccessLevel


@dataclass(eq=False, slots=True)
class AgentAccessGrant(Entity[UUID]):
    tenant_id: UUID
    agent_id: UUID
    access_level: AccessLevel
    granted_by: UUID
    user_id: UUID | None = None
    team_id: UUID | None = None

    def __post_init__(self) -> None:
        if (self.user_id is None) == (self.team_id is None):
            raise ValueError("Exactly one grant subject is required")

    def allows(self, required: AccessLevel) -> bool:
        hierarchy = {
            AccessLevel.VIEW: 1,
            AccessLevel.EXECUTE: 2,
            AccessLevel.MANAGE: 3,
        }
        return hierarchy[self.access_level] >= hierarchy[required]
