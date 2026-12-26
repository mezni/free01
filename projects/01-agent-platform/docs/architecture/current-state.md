# Current Architecture State

## Intended MVP1 boundaries

The repository is structured as a modular monolith with a Python SDK and a VS Code client:

- `identity`: JWT validation and database-backed tenant/team membership.
- `agents`: agent registry, immutable versions, and agent access grants.
- `executions`: execution lifecycle, idempotency, outbox, and worker processing.
- `runtime`: platform-owned Python runtime adapter and trusted implementation registry.
- `hooks`: lifecycle hook contracts, catalog, bindings, and execution policy.
- `tools`: tool catalog contracts, grants, adapter registry, and Tool Gateway.
- `secrets`: provider-neutral secret references and credential resolution.
- `observability`: execution event/trace concepts.
- `sdk`: Python client used by developers and automation.
- `vscode-extension`: developer-facing invocation and monitoring commands.
- `frontend`: administration portal.

The intended dependency rule is that domain code remains independent of FastAPI, SQLAlchemy, external providers, and orchestration frameworks. Application services coordinate domain operations through ports; infrastructure implements those ports; API routes and clients remain adapters.

## What is currently wired

The mounted FastAPI application currently exposes:

- `GET /health/live`
- `GET /health/ready`
- `GET /api/v1/identity/me`
- `POST /api/v1/agents`
- `POST /api/v1/agents/{agent_id}/versions`
- `POST /api/v1/agents/{agent_id}/publish`
- `POST /api/v1/agents/{agent_id}/access`
- `GET /api/v1/agents/{agent_id}/access`
- `DELETE /api/v1/agents/{agent_id}/access/{grant_id}`
- `POST /api/v1/agents/{agent_id}/executions`
- `GET /api/v1/executions/{execution_id}`

The database metadata currently registers identity, agent, agent-access, execution, outbox, execution-event, and hook tables. The local portal is a static shell.

## What is not yet wired

- A local OIDC identity provider and demo user provisioning.
- Execution API can persist an authorized queued execution and outbox message; processing is not wired.
- A shared PostgreSQL worker bootstrap and consistent unit-of-work contract.
- Runtime dispatch from a published definition to a trusted implementation.
- Persistent tool catalog, binding, grant, and tool-call repositories.
- Fully assembled Tool Gateway and GitHub App adapter.
- Hook execution persistence and policy integration.
- Trace/event query endpoints and portal views.

The worker is behind the Compose profile `incomplete-runtime` and is not part of the default local startup.

## Security invariants to preserve during completion

1. Tenant context comes from a verified active membership, not an untrusted tenant header alone.
2. Agent definitions may declare tool requirements but cannot grant permissions.
3. Published agent versions are immutable.
4. Authorization is rechecked at execution time and immediately before tool execution.
5. Credentials are resolved only after authorization succeeds.
6. Only platform-registered adapters and trusted runtime implementations execute.
7. Secrets, raw credentials, and unredacted sensitive payloads never enter logs or traces.
8. Cross-tenant reads must return not-found or denied without disclosing resource existence.

## Runtime replaceability

The intended future orchestration boundary should be a platform-owned application port. LangGraph or Semantic Kernel should be adapters behind that port; neither framework's types should leak into the domain, registry, governance, or Tool Gateway contracts. The current MVP1 runtime is a small trusted Python adapter, not a multi-agent orchestration engine.
