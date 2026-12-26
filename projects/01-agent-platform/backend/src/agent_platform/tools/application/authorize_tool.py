from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ToolAuthorizationContext:
    tenant_id: Any
    agent_id: Any
    agent_version_id: Any
    user_id: Any
