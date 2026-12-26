from pydantic import BaseModel, ConfigDict, Field


class BillingTaskInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    task: str = Field(min_length=1, max_length=2000)
    repository: str = Field(min_length=3, max_length=200)
    base_branch: str = Field(default="main", min_length=1, max_length=100)
    head_branch: str = Field(min_length=1, max_length=100)


class BillingTaskOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str
    pull_url: str | None = None
    status: str
