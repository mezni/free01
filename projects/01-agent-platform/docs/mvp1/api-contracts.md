# MVP1 API Contracts

This document records the contracts currently implemented by the API, and separates them from future contracts that are not yet available.

## 1. Agent registration, versioning, and publication

### Register agent

`POST /api/v1/agents`

```json
{
  "name": "Billing Assistant",
  "description": "Reviews billing changes."
}
```

The caller must be authenticated and have the `tenant_admin` role. The tenant and owner are derived from the authenticated principal.

### Create version

`POST /api/v1/agents/{agent_id}/versions`

```json
{
  "version": "1.0.0",
  "definition": {
    "schema_version": "1.0",
    "agent": { "name": "Billing Assistant", "description": "Reviews billing changes." },
    "runtime": { "type": "python", "entrypoint": "platform.billing_invoice_review:execute" },
    "tools": [],
    "hooks": { "before_execution": [], "after_execution": [] },
    "security": { "required_permissions": ["agent.execute"], "secret_references": [] }
  }
}
```

The server validates and fingerprints the definition. A definition's tool requirements do not grant permission to use those tools.

### Publish version

`POST /api/v1/agents/{agent_id}/publish`

```json
{ "version_id": "published-agent-version-uuid" }
```

## 2. Execution submission (implemented; worker remains incomplete)

`POST /api/v1/agents/{agent_id}/executions`

Optional header: `Idempotency-Key: <1..255 characters>`.

```json
{
  "version_id": "published-agent-version-uuid",
  "input": { "invoice_id": "INV-1001" }
}
```

The server derives tenant and requesting user from the authenticated principal, checks EXECUTE access, verifies the agent and version are published, enforces a 64 KiB JSON input limit, computes a canonical request fingerprint, and persists the execution and `execution.requested` outbox message in the same request transaction.

HTTP 202 response:

```json
{
  "execution_id": "execution-uuid",
  "trace_id": "trace-uuid",
  "agent_id": "agent-uuid",
  "agent_version_id": "agent-version-uuid",
  "status": "queued",
  "created_at": "2026-12-25T15:00:00Z"
}
```

Repeated requests with the same tenant, user, idempotency key, and request fingerprint return the original execution. Reuse of the key with a different request conflicts. A database uniqueness constraint handles concurrent key collisions.

**Important:** the outbox message is persisted, but the worker is not yet wired to the shared PostgreSQL database. Do not expect the status to progress beyond `queued` in this archive.

## 3. Execution status (implemented)

`GET /api/v1/executions/{execution_id}`

The query is tenant-scoped and requires VIEW access to the associated agent. It returns execution identifiers, status, timestamps, and a stable error code. The current endpoint does not return execution output or an event timeline.

## 4. Execution events and traces (planned)

`GET /api/v1/executions/{execution_id}/events` is not implemented. The event schema examples in earlier drafts are design targets only. The portal currently does not query traces.

## 5. Tool Gateway (planned integration)

The Tool Gateway's intended contract is:

1. Resolve an active platform catalog definition.
2. Confirm the immutable agent version declares the tool.
3. Validate input against the tool schema.
4. Re-check an explicit active grant for the exact agent, action, and target scope.
5. Resolve credentials only after authorization succeeds.
6. Invoke a platform-installed adapter.
7. Validate/redact output and persist audit/trace records.

The application service and typed errors exist as scaffolding, but the catalog/grant/call repositories and dependency graph are not wired to the execution worker. The API tool routes are not part of the public MVP1 flow.

## 6. Python SDK contract

```python
from agent_platform_sdk import AgentBuilder

definition = (
    AgentBuilder("billing-assistant", "Billing review")
    .runtime("platform.billing_invoice_review:execute")
    .require_tool("github.pull_request.read")
    .require_tool("github.pull_request.create")
    .hooks(before_execution=("billing.validate_invoice",))
    .security(required_permissions=("agent.execute",))
    .build()
)

payload = definition.to_platform_payload()
```

SDK invocation uses `client.executions.invoke(agent_id, version_id=..., input=...)`. It targets the execution submission endpoint above. It can submit and parse the queued response; it cannot make the incomplete worker run.

## 7. Security invariants

- Tenant, user, and roles are resolved server-side from a validated JWT and active membership.
- A tenant header selects a tenant context; it does not establish membership.
- Agent declarations express requirements, never permissions.
- Published agent versions are immutable.
- Tool authorization is separate from agent EXECUTE authorization.
- Credentials must never be resolved before tool authorization.
- No secret values, bearer tokens, raw prompts, or unredacted business payloads belong in logs or traces.
