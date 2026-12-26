from uuid import UUID

from pydantic import BaseModel, ConfigDict, model_validator

from agent_platform.agents.domain.enums import AccessLevel


class GrantAgentAccessRequest(BaseModel):
    user_id: UUID | None = None
    team_id: UUID | None = None
    access_level: AccessLevel

    @model_validator(mode="after")
    def validate_subject(self):
        if (self.user_id is None) == (self.team_id is None):
            raise ValueError("Specify exactly one of user_id or team_id")
        return self


class AgentAccessGrantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    user_id: UUID | None
    team_id: UUID | None
    access_level: AccessLevel
    granted_by: UUID


class RevokeAgentAccessRequest(BaseModel):
    grant_id: UUID
