import os
from typing import Optional

from agent_platform.secrets.domain.references import SecretReference, SecretValue


class DockerSecretProvider:
    """Docker Secrets provider for MVP1 local development.

    Reads secrets from Docker secrets mounted at /run/secrets/.
    Falls back to environment variables for development.
    """

    async def get_secret(self, reference: SecretReference) -> SecretValue:
        """Retrieve a secret value by its reference.

        Docker secrets are expected at /run/secrets/<reference>.
        If not found (e.g., running outside Docker), fall back to env vars.
        """
        # Try Docker secret path first
        secret_path = f"/run/secrets/{reference.reference}"
        try:
            with open(secret_path, "r") as f:
                value = f.read().strip()
            return SecretValue(value)
        except (FileNotFoundError, IOError):
            pass

        # Fall back to environment variable
        env_var_name = f"SECRET_{reference.reference.upper()}"
        env_value = os.environ.get(env_var_name)
        if env_value is not None:
            return SecretValue(env_value)

        # Last resort: raise a clear error rather than silently returning None
        raise FileNotFoundError(
            f"Secret not found: Docker secret at {secret_path} and env var {env_var_name} not set"
        )
