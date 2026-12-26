from dataclasses import dataclass
from uuid import UUID

from agent_platform.shared_kernel.domain.entity import Entity


@dataclass(eq=False, slots=True)
class User(Entity[UUID]):
    external_subject: str
    email: str
    display_name: str
    is_active: bool = True
