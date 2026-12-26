from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class ToolGrantSubject(StrEnum):
    AGENT = "agent"
    TEAM = "team"
    USER = "user"


@dataclass(frozen=True, slots=True)
class ToolGrant:
    id: UUID
    tenant_id: UUID
    tool_identifier: str
    tool_version: str
    subject_type: ToolGrantSubject
    subject_id: UUID
    allowed_actions: tuple[str, ...]
    resource_scopes: tuple[str, ...]
    granted_by: UUID
    active: bool
