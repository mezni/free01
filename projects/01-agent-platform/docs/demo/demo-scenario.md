# MVP1 Demo Runbook — Current Verified Scope

## Important status

The target demo is **agent definition → VS Code invocation → worker execution → trace in portal**. The reviewed code can register/publish an agent and accept an authorized execution into the PostgreSQL outbox, but it does not yet process that execution or display a trace. This runbook therefore separates the runnable platform-shell/queue demo from the intended end-to-end demo. Do not present the latter as working until the blockers in [REVIEW.md](../REVIEW.md) are closed.

## A. Run the local platform shell

From the repository root on Linux:

```bash
cp .env.example .env
uv lock
uv sync --all-packages --all-groups
npm --prefix frontend ci
docker compose up --build -d
```

Wait until services are healthy:

```bash
docker compose ps
curl --fail http://localhost:8000/health/live
curl --fail http://localhost:8000/health/ready
```

Expected services:

- PostgreSQL: `localhost:5432`
- FastAPI: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- Portal shell: `http://localhost:5173`

Open the portal and Swagger UI. This verifies container startup, database connectivity, migration execution, API health, and frontend serving. It does not verify agent execution.

## B. Verify Python SDK contract tests

```bash
uv run pytest sdk/tests -q
```

The SDK unit tests validate client construction, definition models, and resource behavior with test transports. They do not validate a live API/worker integration.

## C. VS Code extension build check

```bash
cd vscode-extension
npm ci
npm run check-types
npm run compile
```

Open this folder in VS Code and press `F5` to launch the Extension Development Host. The extension can store a development access token in VS Code SecretStorage and its registration flow follows the current agent registry request shapes. Protected API calls still require a valid OIDC token and a seeded active tenant membership.

To run the queue-only VS Code flow when OIDC is configured:

1. Configure `agentPlatform.baseUrl` and `agentPlatform.tenantId` in the Extension Development Host.
2. Run **Agent Platform: Set Access Token** and provide a short-lived OIDC token.
3. Run **Agent Platform: Register Agent** and select the repository's `agent-platform.json`. The command creates the agent and version, then writes the returned IDs into that file.
4. Run **Agent Platform: Publish Agent** and enter the `agent_id` and `version_id` from the file.
5. Run **Agent Platform: Run Agent**. It submits the request and reports the `queued` execution ID.

The extension deliberately does not poll indefinitely or claim that a trace is available: worker processing and the trace viewer are not implemented yet.

## D. Optional authenticated queue demo

This step requires an external OIDC provider and a provisioned active tenant membership. The repository does not ship a local identity provider or seed credentials. The registering principal must have the `tenant_admin` role; the creator owns the agent and can submit executions.

```bash
export AGENT_PLATFORM_URL="http://localhost:8000"
export AGENT_PLATFORM_TENANT_ID="<tenant-uuid>"
export AGENT_PLATFORM_TOKEN="<short-lived-oidc-token>"
uv run python examples/billing-agent/register.py
```

The script registers and publishes the Billing Assistant and prints the real agent/version UUIDs. Then submit an execution:

```bash
export AGENT_PLATFORM_AGENT_ID="<agent-uuid-from-previous-command>"
export AGENT_PLATFORM_VERSION_ID="<version-uuid-from-previous-command>"
uv run python examples/billing-agent/run.py
```

The expected response is an execution ID, trace ID, and `queued` status. The execution and `execution.requested` outbox message are committed together. The worker is not yet connected to PostgreSQL, so the status will remain `queued`; this is an API/outbox demonstration, not an agent-runtime demonstration.

You can query the status directly:

```bash
curl --fail \
  -H "Authorization: Bearer ${AGENT_PLATFORM_TOKEN}" \
  -H "X-Tenant-ID: ${AGENT_PLATFORM_TENANT_ID}" \
  "${AGENT_PLATFORM_URL}/api/v1/executions/<execution-uuid>"
```

## E. End-to-end scenario — not yet executable

The intended full walkthrough remains:

1. Admin registers an agent and creates a version.
2. Admin publishes the version.
3. Admin grants EXECUTE access to a user/team.
4. Developer invokes the published version from VS Code.
5. Worker loads the immutable version and executes the trusted implementation.
6. Tool Gateway rechecks tool grants before resolving credentials or invoking adapters.
7. Portal displays execution status, event timeline, and trace.

The execution API can now queue requests, but the full flow is blocked by worker persistence/bootstrap, tool catalog/grant persistence and adapter injection, missing local OIDC setup, and trace/portal API integration. See [REVIEW.md](../REVIEW.md) for exact findings.

## F. Stop and reset

```bash
docker compose down
```

Destructive database reset:

```bash
docker compose down -v
```
