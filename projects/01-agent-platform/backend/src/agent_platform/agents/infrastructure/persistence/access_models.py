import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKeyConstraint,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from agent_platform.infrastructure.persistence.base import Base


class AgentAccessGrantModel(Base):
    __tablename__ = "agent_access_grants"
    __table_args__ = (
        CheckConstraint(
            "(user_id IS NOT NULL AND team_id IS NULL) OR "
            "(user_id IS NULL AND team_id IS NOT NULL)",
            name="ck_agent_access_grants_exactly_one_subject",
        ),
        UniqueConstraint(
            "tenant_id",
            "agent_id",
            "user_id",
            name="uq_agent_access_grants_agent_user",
        ),
        UniqueConstraint(
            "tenant_id",
            "agent_id",
            "team_id",
            name="uq_agent_access_grants_agent_team",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "agent_id"],
            ["agents.tenant_id", "agents.id"],
            name="fk_agent_access_grants_agent",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["tenant_memberships.tenant_id", "tenant_memberships.user_id"],
            name="fk_agent_access_grants_tenant_user",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "team_id"],
            ["teams.tenant_id", "teams.id"],
            name="fk_agent_access_grants_tenant_team",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "granted_by"],
            ["tenant_memberships.tenant_id", "tenant_memberships.user_id"],
            name="fk_agent_access_grants_granted_by",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    agent_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    user_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    team_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    access_level: Mapped[str] = mapped_column(String(30), nullable=False)
    granted_by: Mapped[uuid.UUID] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
