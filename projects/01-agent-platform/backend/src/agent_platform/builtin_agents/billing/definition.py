from pydantic import BaseModel, ConfigDict, Field


class BillingTaskInput(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    task: str = Field(min_length=10, max_length=2000)
    repository: str = Field(pattern=r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
    base_branch: str = Field(min_length=1, max_length=128)
    head_branch: str = Field(min_length=1, max_length=128)


class BillingTaskOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    summary: str = Field(min_length=1, max_length=2000)
    pull_request_url: str | None = None
    status: str
