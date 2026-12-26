from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import UUID as SQLAlchemyUUID, String, Text, Index, JSON
from sqlalchemy.orm import Mapped, mapped_column

from agent_platform.infrastructure.persistence.base import Base, TimestampMixin


class ExecutionEventModel(TimestampMixin, Base):
    __tablename__ = "execution_events"

    id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=True), primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True), nullable=False, index=True
    )
    execution_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True), nullable=False, index=True
    )
    sequence: Mapped[int] = mapped_column(nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    trace_id: Mapped[UUID | None] = mapped_column(SQLAlchemyUUID(as_uuid=True), nullable=True)
    span_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(nullable=False)

    __table_args__ = (
        Index(
            "ix_execution_events_exec_sequence",
            "execution_id",
            "sequence",
        ),
    )
