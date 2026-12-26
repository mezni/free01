from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class Principal:
    user_id: UUID
    tenant_id: UUID
    issuer: str
    subject: str
    email: str | None
    roles: frozenset[str]
    team_ids: frozenset[UUID]

    @property
    def is_authenticated(self) -> bool:
        return True

    def has_role(self, *roles: str) -> bool:
        return bool(self.roles.intersection(roles))
