from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class AgentPlatformConfig:
    base_url: str
    tenant_id: UUID
    timeout_seconds: float = 30.0

    def __post_init__(self) -> None:
        if not self.base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must use HTTP or HTTPS")
        if self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")

    @property
    def normalized_base_url(self) -> str:
        return self.base_url.rstrip("/")
