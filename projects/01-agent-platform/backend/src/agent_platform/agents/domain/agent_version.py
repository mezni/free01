from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from agent_platform.shared_kernel.domain.entity import Entity
from agent_platform.agents.domain.enums import VersionStatus


@dataclass(eq=False, slots=True)
class AgentVersion(Entity[UUID]):
    agent_id: UUID
    version: str
    definition: dict[str, Any]
    definition_hash: str
    status: VersionStatus = VersionStatus.DRAFT
    published_at: datetime | None = None

    def publish(self, published_at: datetime) -> None:
        if self.status != VersionStatus.DRAFT:
            raise ValueError("Only draft versions can be published")
        self.status = VersionStatus.PUBLISHED
        self.published_at = published_at

    def deprecate(self) -> None:
        if self.status != VersionStatus.PUBLISHED:
            raise ValueError("Only published versions can be deprecated")
        self.status = VersionStatus.DEPRECATED
