from datetime import UTC, datetime
from uuid import UUID
from typing import Protocol, TypeVar


class Command:
    """Marker base class for application commands."""

    __slots__ = ()


class Query:
    """Marker base class for application queries."""

    __slots__ = ()


CommandT = TypeVar("CommandT", bound=Command)
ResultT = TypeVar("ResultT")


class CommandHandler(Protocol[CommandT, ResultT]):
    async def handle(self, command: CommandT) -> ResultT: ...


class QueryHandler(Protocol[CommandT, ResultT]):
    async def handle(self, query: Query) -> ResultT: ...


class CurrentPrincipal:
    """Principal (identity + permissions) for the authenticated caller."""

    __slots__ = ("user_id", "tenant_id", "roles")

    user_id: UUID
    tenant_id: UUID
    roles: frozenset[str]

    def __init__(self, user_id: UUID, tenant_id: UUID, roles: frozenset[str]) -> None:
        self.user_id = user_id
        self.tenant_id = tenant_id
        self.roles = roles
