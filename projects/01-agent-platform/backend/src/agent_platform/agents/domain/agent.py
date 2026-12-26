from dataclasses import dataclass
from uuid import UUID

from agent_platform.shared_kernel.domain.aggregate_root import AggregateRoot
from agent_platform.agents.domain.enums import AgentStatus


@dataclass(eq=False, slots=True)
class Agent(AggregateRoot[UUID]):
    tenant_id: UUID
    owner_user_id: UUID
    name: str
    slug: str
    description: str
    status: AgentStatus = AgentStatus.DRAFT
    published_version_id: UUID | None = None

    def publish(self, version_id: UUID) -> None:
        if self.status == AgentStatus.ARCHIVED:
            raise ValueError("Archived agents cannot be published")
        self.published_version_id = version_id
        self.status = AgentStatus.PUBLISHED

    def archive(self) -> None:
        if self.status == AgentStatus.ARCHIVED:
            return
        self.status = AgentStatus.ARCHIVED
        self.published_version_id = None

    def rename(self, name: str, description: str) -> None:
        if self.status == AgentStatus.ARCHIVED:
            raise ValueError("Archived agents cannot be modified")
        if not name.strip():
            raise ValueError("Agent name is required")
        self.name = name.strip()
        self.description = description.strip()
