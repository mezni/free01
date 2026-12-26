# Code Review — Uploaded `agent-platform.zip`

Review date: 2026-12-25/26

## Executive summary

The archive contains a useful amount of domain and infrastructure scaffolding, but it was not an executable end-to-end MVP1. The initial `uv run pytest -q` failed during collection because the Python workspace metadata and package definitions were absent. Static inspection found additional startup, schema, API, worker, and VS Code build blockers.

This review applies fixes for the repository/build shell and a subset of deterministic defects. It does **not** claim that the complete agent execution demo is now working. The remaining blockers are listed below.

## Findings and changes applied

| Severity | Finding | Change in this review |
|---|---|---|
| Critical | Root workspace and backend/SDK package manifests were missing | Added root `pyproject.toml`, backend and SDK package manifests, Python version declaration, development dependency group, and workspace configuration |
| Critical | Dockerfile copied a nonexistent `uv.lock` | Docker build now resolves/syncs workspace metadata without requiring a checked-in lock file at image-build start; local setup generates `uv.lock` with `uv lock` |
| Critical | Compose required an absent `.env`, used an inconsistent DB password, and did not start the portal | Added `.env.example`, Compose defaults, migration job, PostgreSQL health check, API, portal, and an opt-in worker profile |
| Critical | Alembic migrations had multiple roots and empty revisions | Replaced the broken graph with a single clean-install baseline and async PostgreSQL Alembic environment |
| High | Alembic environment rewrote a PostgreSQL URL to SQLite | Removed the URL rewrite; migrations now use the configured PostgreSQL async URL |
| High | ORM metadata had duplicate execution trace indexes | Removed the duplicate index declaration; verified metadata can create the registered schema on SQLite |
| High | Execution-event model was defined twice under the same table name | Consolidated the observability import path to the shared persistence model and added trace/span columns to that model |
| High | Execution domain required `created_at` even though lifecycle tests and direct domain construction omitted it | Added a UTC default factory and a worker terminal-transition method |
| High | Execution ORM/repository mapping omitted timestamps, JSON serialization, request fingerprints, and a uniqueness constraint | Added the missing fields, JSON serialization/deserialization, tenant-scoped reads, update support, and an idempotency uniqueness constraint |
| High | Execution API router used `Depends(None)` placeholders and was not mounted | Added request-scoped dependency providers, tenant/agent access checks, submit/status routes, and mounted the router |
| High | Execution submission used a timestamp-derived ID, opened a nonexistent nested session helper, and did not atomically persist an outbox message | Reworked submission to use UUIDs, canonical request fingerprints, injected repositories, and same-session execution/outbox persistence |
| High | Tool grant checks did not consistently bind action/resource grants to the exact agent | Tightened the in-memory authorization check to require matching tenant, agent subject, action, and resource scope; empty scopes now deny by default |
| High | Several modules had missing imports, invalid Pydantic annotations, or imports from nonexistent modules | Fixed the obvious module import defects, added typed tool-gateway error classes, repaired tool schema/router imports, and added missing billing schema/protocol contracts |
| High | `SecretValue.__repr__` referenced a nonexistent attribute and could expose an unsafe representation | Changed repr to a redacted value and added a best-effort close method; Python does not guarantee memory zeroization |
| High | Frontend had no Vite entry HTML or stylesheet, and referenced an unsupported Vite config option | Added `index.html` and `styles.css`; simplified Vite config |
| High | VS Code compile script referenced a missing `esbuild.mjs` | Added the esbuild bundler entry point |
| Medium | VS Code registration/publish commands did not match the current backend request schemas | Registration now creates the agent then its version; publish sends the required `version_id`; IDs are written back to the definition JSON |
| Medium | VS Code execution polling left a cancellation subscription registered after each poll interval | Dispose the subscription on both timeout and cancellation |
| Medium | Browser CORS did not allow `X-Tenant-ID` | Added `X-Tenant-ID` to allowed headers |
| Medium | README/demo instructions claimed services and GitHub PR workflow that were not present | Rewrote README, installation guide, and demo runbook to state what is and is not runnable |

## Validation performed in this review environment

| Check | Result | Notes |
|---|---|---|
| Python compileall | PASS | `backend/src` and `sdk/src` compile syntactically |
| SDK tests | PASS | `27 passed` using the preinstalled test environment |
| Targeted backend tests | PASS with a temporary local `structlog` stub | `49 passed` across execution lifecycle/submission, route registration, ORM schema, tool authorization, worker fail-fast guard, core, runtime, and domain tests |
| ORM metadata import and schema creation | PASS | All 13 registered MVP1 tables created on an in-memory SQLite engine |
| Backend module import sweep | PASS with a temporary local `structlog` stub | No remaining import errors in the sweep; the stub was only a review-environment aid and is not part of the project |
| FastAPI app import and route enumeration | PASS with a temporary local `structlog` stub | Confirms the mounted API exposes agent registry/access, identity, execution submit/status, and health routes |
| Full backend test suite | BLOCKED by environment dependencies | `75 passed, 5 skipped, 6 failed, 86 errors`; the failures/errors are caused by missing `aiosqlite` and `asyncpg` in this environment. Network access was unavailable to install them. `structlog` was supplied only as a temporary import/test stub |
| `uv lock` | BLOCKED | Network access was unavailable and the Python 3.12 standalone interpreter was not cached |
| Frontend `npm ci` | BLOCKED | Offline npm cache lacked a package tarball; no network access was available |
| VS Code extension build | NOT RUN | npm dependencies could not be installed in this environment |
| Docker Compose build/start | NOT RUN | Docker daemon/build verification was not available in this environment |

Do not interpret the passing SDK tests or metadata test as evidence that the full API/worker path works.

## Remaining blockers before the advertised MVP1 demo

### 1. Authentication and local identity provisioning

- No Keycloak/OIDC service, realm export, demo signing key, or token-generation utility is included.
- The API requires a valid JWT and an active database-backed tenant membership.
- Demo seed scripts in the original archive were placeholders and used ORM fields that do not exist. They have not been retained as a fake successful setup.
- A repeatable local OIDC configuration and safe tenant/user/team seed command are still required.

### 2. Execution API and worker

- The execution submit/status routes are mounted. Submission checks EXECUTE access, published agent/version state, canonical JSON size, and idempotency fingerprint, then persists the execution and outbox message in the same request transaction.
- The status route scopes lookup to the active tenant and checks VIEW access.
- The worker is not operational. This review replaced the original process-local SQLite placeholder with an explicit fail-fast guard. The outbox repository, worker claim loop, execution unit of work, runtime dispatcher, and trace writer still need a consistent PostgreSQL composition root.
- The API can therefore accept a request and return `queued`, but no worker currently consumes the PostgreSQL outbox message. The SDK/VS Code can submit only after an external OIDC provider and tenant membership are configured.

### 3. Tool Gateway and GitHub integration

- Tool catalog, bindings, grants, tool-call persistence, audit writer, schema validator, and credential resolver are not assembled into a complete dependency graph.
- The billing workflow's `_execute_tool_with_auth` constructs a gateway with `None` dependencies and raises `NotImplementedError`.
- The GitHub adapter is not a production GitHub App implementation; no app installation, token minting, approved repository configuration, or actual pull request integration is wired.
- Therefore the archive does not create a real GitHub pull request.

### 4. Hooks, trace API, and portal

- Hook execution has incomplete persistence/dependency wiring and contains a route-local in-memory database placeholder.
- Trace/event persistence has inconsistent model and repository implementations and does not expose a complete query API.
- The React portal is currently a static shell. It does not list agents, executions, tool calls, or traces.

### 5. Definition and VS Code API consistency

- Agent registration/version/publish request shapes have been aligned in the VS Code commands, but the full definition schema and publication-time binding persistence still need end-to-end contract tests.
- VS Code execution calls now target the mounted submit endpoint, but the worker and trace UI remain incomplete.
- The VS Code extension stores a manually supplied token in SecretStorage; this is a local development mechanism, not the final enterprise OIDC/PKCE flow.

## Migration warning

The previous migration files in the uploaded archive had multiple roots, including empty revisions. This review replaces them with a single baseline migration for a **fresh local database**. If this project has already been applied to any database that contains data you need, do not run the replacement baseline against it. Export/back up the database and create a deliberate migration reconciliation plan first.

The baseline uses registered SQLAlchemy metadata to create the initial MVP1 schema. Once a shared environment exists, freeze this baseline and use explicit Alembic operations for all subsequent changes.

## Recommended next implementation order

1. Add a local OIDC provider configuration and an idempotent seed command that uses the real ORM schema.
2. Implement a PostgreSQL-backed worker with atomic outbox claims, lease recovery, and an explicit unit of work.
3. Wire the immutable agent version to a platform-owned trusted runtime implementation.
4. Implement persisted tool catalog/bindings/grants and inject the Tool Gateway into the runtime; only then wire GitHub App operations.
5. Add hook execution and trace/event query APIs.
6. Connect the React portal to real API endpoints and add full E2E/security tests.

Until those steps pass, demonstrate the local platform shell and, when an external OIDC provider plus a provisioned tenant membership are available, the API queueing flow described in [the demo runbook](demo/demo-scenario.md).
