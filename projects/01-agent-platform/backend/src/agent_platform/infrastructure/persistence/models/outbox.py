from datetime import UTC, datetime, timedelta

from uuid import UUID

from sqlalchemy import UUID as SQLAlchemyUUID, String, Text, Index, or_, text
from sqlalchemy.orm import Mapped, mapped_column

from agent_platform.infrastructure.persistence.base import Base, TimestampMixin


class OutboxMessageModel(TimestampMixin, Base):
    __tablename__ = "outbox_messages"

    id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=True), primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=True), nullable=False)
    aggregate_id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=True), nullable=False)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    payload: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
    )
    published_at: Mapped[datetime | None] = mapped_column(
        nullable=True,
    )
    attempt_count: Mapped[int] = mapped_column(nullable=False, default=0)
    last_error: Mapped[str | None] = mapped_column(String(500), nullable=True)
    claimed_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    claimed_at: Mapped[datetime | None] = mapped_column(nullable=True)
    lease_expires_at: Mapped[datetime | None] = mapped_column(nullable=True)
    processed_at: Mapped[datetime | None] = mapped_column(nullable=True)

    __table_args__ = (
        Index(
            "ix_outbox_unpublished_created",
            "published_at",
            "created_at",
            postgresql_where=published_at.is_(None),
        ),
        Index("ix_outbox_tenant_created", "tenant_id", "created_at"),
        Index(
            "ix_outbox_claimed_expired",
            "lease_expires_at",
            postgresql_where=or_(
                text("claimed_by IS NOT NULL"),
                text("lease_expires_at IS NOT NULL"),
            ),
        ),
    )
