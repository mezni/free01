from uuid import UUID
from datetime import UTC, datetime
from sqlalchemy import (
    UUID as SQLAlchemyUUID,
    String,
    Text,
    DateTime,
    Boolean,
    Integer,
    UniqueConstraint,
    ForeignKey,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from agent_platform.infrastructure.persistence.base import Base


class HookCatalogModel(Base):
    __tablename__ = "hook_catalog"

    id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=True), primary_key=True)
    identifier: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    version: Mapped[str] = mapped_column(String(32), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    hook_point: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")
    timeout_seconds: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    allowed_tenants: Mapped[str | None] = mapped_column(
        String, nullable=True
    )  # JSON-encoded frozenset
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        Index("ix_hook_catalog_identifier_version", "identifier", "version"),
        Index("ix_hook_catalog_status", "status"),
    )


class AgentHookBindingsModel(Base):
    __tablename__ = "agent_hook_bindings"

    id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=True), primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True), nullable=False, index=True
    )
    agent_id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=True), nullable=False, index=True)
    agent_version_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True), nullable=False, index=True
    )
    hook_identifier: Mapped[str] = mapped_column(String(128), nullable=False)
    hook_version: Mapped[str] = mapped_column(String(32), nullable=False)
    hook_point: Mapped[str] = mapped_column(String(50), nullable=False)
    execution_order: Mapped[int] = mapped_column(Integer, nullable=False)
    failure_policy: Mapped[str] = mapped_column(String(20), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    created_by: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=True), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "agent_version_id",
            "hook_point",
            "execution_order",
            name="uq_agent_version_hook_point_order",
        ),
        UniqueConstraint(
            "agent_version_id",
            "hook_identifier",
            "hook_version",
            "hook_point",
            name="uq_agent_version_hook_identifier",
        ),
        Index("ix_agent_hook_bindings_tenant", "tenant_id"),
        Index("ix_agent_hook_bindings_agent_version", "agent_id", "agent_version_id"),
    )
