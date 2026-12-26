from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class AgentToolBinding:
    id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    tool_identifier: str
    tool_version: str
    required: bool
