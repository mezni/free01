from collections.abc import Callable

from agent_platform.hooks.domain.contracts import HookRequest, HookResult


HookCallable = Callable[[HookRequest], HookResult]


class TrustedHookRegistry:
    def __init__(self) -> None:
        self._handlers: dict[tuple[str, str], HookCallable] = {}

    def register(
        self,
        identifier: str,
        version: str,
        handler: HookCallable,
    ) -> None:
        key = (identifier, version)

        if not identifier or not version:
            raise ValueError("Hook identifier and version are required")

        if key in self._handlers:
            raise ValueError("Hook registration already exists")

        self._handlers[key] = handler

    def resolve(self, identifier: str, version: str) -> HookCallable:
        handler = self._handlers.get((identifier, version))

        if handler is None:
            raise KeyError("Trusted hook implementation not found")

        return handler
