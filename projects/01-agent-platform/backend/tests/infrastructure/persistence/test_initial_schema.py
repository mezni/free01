from sqlalchemy import create_engine, inspect

from agent_platform.infrastructure.persistence.base import Base
from agent_platform.identity.infrastructure.persistence import models as _identity_models  # noqa: F401
from agent_platform.agents.infrastructure.persistence import models as _agent_models  # noqa: F401
from agent_platform.agents.infrastructure.persistence import access_models as _access_models  # noqa: F401
from agent_platform.infrastructure.persistence.models import execution as _execution_model  # noqa: F401
from agent_platform.infrastructure.persistence.models import outbox as _outbox_model  # noqa: F401
from agent_platform.infrastructure.persistence.models import execution_event as _event_model  # noqa: F401
from agent_platform.hooks.infrastructure.persistence import models as _hook_models  # noqa: F401


def test_initial_metadata_creates_all_registered_tables() -> None:
    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)
        tables = set(inspect(engine).get_table_names())
        assert {
            "users",
            "tenants",
            "tenant_memberships",
            "teams",
            "team_memberships",
            "agents",
            "agent_versions",
            "agent_access_grants",
            "executions",
            "outbox_messages",
            "execution_events",
            "hook_catalog",
            "agent_hook_bindings",
        } <= tables
    finally:
        engine.dispose()
