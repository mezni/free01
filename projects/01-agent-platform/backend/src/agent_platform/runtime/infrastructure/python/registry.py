from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from agent_platform.runtime.domain.contracts import (
    RuntimeContext,
    RuntimeResult,
)


AgentCallable = Callable[
    [RuntimeContext, dict[str, Any]],
    RuntimeResult,
]


@dataclass(frozen=True, slots=True)
class AgentRegistration:
    implementation_key: str
    handler: AgentCallable


class TrustedAgentRegistry:
    def __init__(self) -> None:
        self._registrations: dict[str, AgentRegistration] = {}

    def register(
        self,
        implementation_key: str,
        handler: AgentCallable,
    ) -> None:
        if not implementation_key or implementation_key in self._registrations:
            raise ValueError("Invalid or duplicate implementation key")

        self._registrations[implementation_key] = AgentRegistration(
            implementation_key=implementation_key,
            handler=handler,
        )

    def resolve(self, implementation_key: str) -> AgentCallable:
        registration = self._registrations.get(implementation_key)
        if registration is None:
            raise KeyError("Trusted agent implementation not found")

        return registration.handler
