from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ObservabilitySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="OTEL_",
        env_file=".env",
        extra="ignore",
    )

    service_name: str = "agent-platform-api"
    service_version: str = "0.1.0"
    environment: str = "local"
    exporter_otlp_endpoint: str | None = None
    traces_enabled: bool = True
    metrics_enabled: bool = True
    insecure: bool = False
