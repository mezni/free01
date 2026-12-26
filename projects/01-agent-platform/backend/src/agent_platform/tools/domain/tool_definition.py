from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ToolDefinition:
    id: UUID
    identifier: str
    version: str
    display_name: str
    description: str
    adapter_key: str
    input_schema: dict
    output_schema: dict
    active: bool
    requires_credential: bool
    credential_profile: str | None
    max_timeout_seconds: int
