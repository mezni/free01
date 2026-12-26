from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from agent_platform_sdk.transport.http import HttpTransport


class ExecutionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    execution_id: UUID
    trace_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    status: str
    created_at: datetime | None = None


class ExecutionStatusResponse(ExecutionResponse):
    model_config = ConfigDict(extra="forbid")

    started_at: Any | None = None
    completed_at: Any | None = None
    error_code: Any | None = None


class ExecutionResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    async def invoke(
        self,
        agent_id: UUID,
        *,
        version_id: UUID,
        input: dict,
        idempotency_key: str | None = None,
    ) -> ExecutionResponse:
        headers: dict[str, str] = {}
        if idempotency_key is not None:
            headers["Idempotency-Key"] = idempotency_key

        response = await self._transport.request(
            "POST",
            f"/api/v1/agents/{agent_id}/executions",
            json={
                "version_id": str(version_id),
                "input": input,
            },
            headers=headers,
        )
        return ExecutionResponse.model_validate(response)

    async def get(self, execution_id: UUID) -> ExecutionStatusResponse:
        response = await self._transport.request(
            "GET",
            f"/api/v1/executions/{execution_id}",
        )
        return ExecutionStatusResponse.model_validate(response)
