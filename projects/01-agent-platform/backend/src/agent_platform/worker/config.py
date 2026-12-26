from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class WorkerSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="WORKER_",
        extra="ignore",
    )

    poll_interval_seconds: float = Field(default=1.0, gt=0)
    outbox_lease_seconds: int = Field(default=120, ge=10)
    execution_lease_seconds: int = Field(default=90, ge=10)
    max_attempts: int = Field(default=5, ge=1)
    execution_timeout_seconds: int = Field(default=60, ge=1)
