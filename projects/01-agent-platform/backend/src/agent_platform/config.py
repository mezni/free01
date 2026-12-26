from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "agent-platform"
    app_env: Literal["local", "development", "test", "staging", "production"] = "local"
    app_version: str = "0.1.0"

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    database_url: SecretStr = SecretStr(
        "postgresql+asyncpg://agent_platform:local_dev_only_change_me@localhost:5432/agent_platform"
    )

    cors_origins: str = "http://localhost:5173"

    api_prefix: str = "/api/v1"

    correlation_id_header: str = "X-Correlation-ID"

    oidc_issuer: str = "http://localhost:8080/realms/agent-platform"
    oidc_audience: str = "agent-platform-api"
    oidc_jwks_url: str = "http://localhost:8080/realms/agent-platform/protocol/openid-connect/certs"

    jwt_algorithms: str = "RS256"

    @property
    def jwt_algorithm_list(self) -> tuple[str, ...]:
        return tuple(
            algorithm.strip() for algorithm in self.jwt_algorithms.split(",") if algorithm.strip()
        )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
