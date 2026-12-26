"""Async Alembic environment for the shared PostgreSQL database."""

import asyncio
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from agent_platform.config import get_settings
from agent_platform.infrastructure.persistence.base import Base

# Import every mapped model so the metadata is complete for migrations.
from agent_platform.identity.infrastructure.persistence import models as _identity_models  # noqa: F401,E402
from agent_platform.agents.infrastructure.persistence import models as _agent_models  # noqa: F401,E402
from agent_platform.agents.infrastructure.persistence import access_models as _access_models  # noqa: F401,E402
from agent_platform.infrastructure.persistence.models import execution as _execution_model  # noqa: F401,E402
from agent_platform.infrastructure.persistence.models import outbox as _outbox_model  # noqa: F401,E402
from agent_platform.infrastructure.persistence.models import execution_event as _event_model  # noqa: F401,E402
from agent_platform.hooks.infrastructure.persistence import models as _hook_models  # noqa: F401,E402

config = context.config
if config.config_file_name and Path(config.config_file_name).is_file():
    fileConfig(config.config_file_name)

settings = get_settings()
config.set_main_option(
    "sqlalchemy.url", settings.database_url.get_secret_value().replace("%", "%%")
)
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    try:
        async with connectable.connect() as connection:
            await connection.run_sync(do_run_migrations)
    finally:
        await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_async_migrations())
