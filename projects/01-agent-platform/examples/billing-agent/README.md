# Billing Agent Example

This example demonstrates the SDK's declarative definition and the intended register/version/publish request sequence.

## Build the definition

```bash
uv run python examples/billing-agent/agent.py
```

## Register and publish

This requires a valid OIDC access token and a database-backed active tenant membership. The platform does not include a local OIDC provider or demo membership seeder yet.

```bash
export AGENT_PLATFORM_URL="http://localhost:8000"
export AGENT_PLATFORM_TENANT_ID="<tenant-uuid>"
export AGENT_PLATFORM_TOKEN="<short-lived-oidc-token>"
uv run python examples/billing-agent/register.py
```

The script prints the real agent and version IDs returned by the API.

## Execution status

`run.py` uses the SDK's current `executions.invoke` method, but the execution API route, worker persistence, and trusted billing runtime are not fully wired in this archive. Do not expect it to complete an execution yet. See [`docs/REVIEW.md`](../../docs/REVIEW.md) for the remaining work.

Agent definitions declare tool requirements; they do not grant tool permissions. Never add credentials or tokens to the definition file.
