from agent_platform.config import Settings


def test_default_configuration() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_name == "agent-platform"
    assert settings.app_env == "local"
    assert settings.api_prefix == "/api/v1"


def test_cors_origins_are_parsed() -> None:
    settings = Settings(
        _env_file=None,
        cors_origins="http://localhost:5173, https://example.com",
    )

    assert settings.cors_origin_list == [
        "http://localhost:5173",
        "https://example.com",
    ]


def test_production_detection() -> None:
    settings = Settings(
        _env_file=None,
        app_env="production",
    )

    assert settings.is_production is True
