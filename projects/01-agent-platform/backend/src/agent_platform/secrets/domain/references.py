from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class SecretReference:
    """A reference to a secret, never the secret value itself."""

    provider: str
    reference: str


class SecretValue:
    """Wrapper for a secret value with controlled access.

    Python cannot guarantee reliable zeroization of immutable strings,
    so this wrapper provides a small boundary and intentional reveal method.
    """

    def __init__(self, value: str) -> None:
        self._value = value

    def reveal_for_adapter(self) -> str:
        """Reveal the secret value for use by a trusted adapter.

        Adapters must call this explicitly. The value must not be serialized,
        logged, or included in trace attributes.
        """
        return self._value

    async def close(self) -> None:
        # Python cannot guarantee zeroization; drop the reference promptly.
        self._value = ""

    def __repr__(self) -> str:
        return "SecretValue([REDACTED])"


class SecretProviderPort(Protocol):
    async def get_secret(
        self,
        reference: SecretReference,
    ) -> SecretValue:
        """Retrieve a secret value by its reference.

        The provider must verify:
        1. The reference is registered for the tenant
        2. The caller is permitted to use the credential profile
        3. The operation is authorized
        """
        ...
