from typing import Any

from agent_platform.secrets.domain.references import SecretReference, SecretValue
from agent_platform.secrets.infrastructure.providers.docker_secrets import (
    DockerSecretProvider,
)


class SimpleCredentialResolver:
    """Simple credential resolver for MVP1.

    Supports service identity mode (required for MVP1) and delegated identity
    (interface only initially).
    """

    def __init__(self, provider: Any = None) -> None:
        self._provider = provider or DockerSecretProvider()

    async def resolve(
        self,
        *,
        tenant_id: Any,
        agent_id: Any,
        credential_profile: str,
    ) -> SecretValue:
        """Resolve a credential by profile name.

        Security rule: credential resolution must NOT precede authorization.
        The gateway must authorize the tool invocation first, then resolve
        credentials only for approved invocations.
        """
        # In MVP1, we use Docker Secrets. The profile maps to a secret reference.
        # The reference is constructed from the tenant and profile.
        reference = SecretReference(
            provider="docker",
            reference=f"{tenant_id}:{credential_profile}",
        )

        # Resolve from the provider
        secret = await self._provider.get_secret(reference)

        # Critical: Never include secret values in logs, traces, or audit events
        # The secret is only revealed to the adapter at execution time

        return secret
