"""Initial MVP1 schema.

Revision ID: 20261225_0001
Revises:

This baseline intentionally creates the metadata registered by the MVP1 ORM
models. Future schema changes must use explicit Alembic operations rather than
modifying this baseline after it has been applied to a shared environment.
"""

from alembic import op

from agent_platform.infrastructure.persistence.base import Base
from agent_platform.identity.infrastructure.persistence import models as _identity_models  # noqa: F401
from agent_platform.agents.infrastructure.persistence import models as _agent_models  # noqa: F401
from agent_platform.agents.infrastructure.persistence import access_models as _access_models  # noqa: F401
from agent_platform.infrastructure.persistence.models import execution as _execution_model  # noqa: F401
from agent_platform.infrastructure.persistence.models import outbox as _outbox_model  # noqa: F401
from agent_platform.infrastructure.persistence.models import execution_event as _event_model  # noqa: F401
from agent_platform.hooks.infrastructure.persistence import models as _hook_models  # noqa: F401

revision = "20261225_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    Base.metadata.drop_all(bind=op.get_bind())
