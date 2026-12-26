from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SubmitExecutionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version_id: UUID
    input: dict[str, Any] = Field(default_factory=dict)


class ExecutionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    execution_id: UUID
    trace_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    status: str
    created_at: datetime


class ExecutionStatusResponse(ExecutionResponse):
    started_at: datetime | None = None
    completed_at: datetime | None = None
    error_code: str | None = None
