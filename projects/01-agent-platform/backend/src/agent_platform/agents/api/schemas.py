from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RegisterAgentRequest(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str = Field(default="", max_length=4000)


class CreateAgentVersionRequest(BaseModel):
    version: str = Field(pattern=r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
    definition: dict[str, Any]


class PublishAgentRequest(BaseModel):
    version_id: UUID


class AgentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    owner_user_id: UUID
    name: str
    slug: str
    description: str
    status: str
    published_version_id: UUID | None


class AgentVersionResponse(BaseModel):
    id: UUID
    agent_id: UUID
    version: str
    definition_hash: str
    status: str
    published_at: datetime | None
