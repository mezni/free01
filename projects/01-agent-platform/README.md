# agent-platform

A local development foundation for a governed enterprise agent platform.

The intended MVP1 scenario is:

1. An administrator defines an agent and its required hooks/tools.
2. The administrator registers and publishes an immutable agent version.
3. Access is granted to approved users or teams.
4. A developer invokes the agent from the Python SDK or VS Code.
5. The platform authorizes execution and tool use, then records an execution trace.

> **Current archive status:** this repository is an incomplete MVP1 implementation, not yet an end-to-end working agent platform. The local API/portal/database shell can be started and health-checked. Agent registration requires an external OIDC provider. Execution submission and status lookup are wired and can persist a `queued` execution. Worker processing, the Tool Gateway persistence adapters, and the trace portal are not fully wired. See [the code review](docs/REVIEW.md) before attempting the full agent demo.

## Technology baseline

- Python 3.12+
- `uv` for Python environment and dependency management
- FastAPI, Pydantic v2, SQLAlchemy 2, Alembic
- PostgreSQL 17
- React, TypeScript, Vite
- VS Code extension (TypeScript)
- Docker Compose

## Quick start (Linux)

Prerequisites and detailed steps: [Installation](docs/development/installation.md).

```bash
cp .env.example .env
uv lock
uv sync --all-packages --all-groups
npm --prefix frontend ci

docker compose up --build -d
docker compose ps
curl --fail http://localhost:8000/health/live
curl --fail http://localhost:8000/health/ready
```

Open:

- Portal shell: http://localhost:5173
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

The portal is currently a visual shell; it does not yet display persisted agents or traces.

## Development commands

```bash
uv run pytest
uv run ruff check backend sdk
uv run ruff format --check backend sdk
uv run --package agent-platform-backend alembic -c backend/alembic.ini upgrade head
cd frontend && npm run build
cd vscode-extension && npm ci && npm run check-types && npm run compile
```

## Documentation

- [Code review and known limitations](docs/REVIEW.md)
- [Installation and local setup](docs/development/installation.md)
- [Current architecture and runtime boundaries](docs/architecture/current-state.md)
- [Demo runbook and acceptance status](docs/demo/demo-scenario.md)
- [Agent definition contract](docs/agent-definition-v1.md)
- [MVP1 API contracts](docs/mvp1/api-contracts.md)
- [MVP1 integration checklist](docs/mvp1/integration-checklist.md)

## Stop services

```bash
docker compose down
```

Delete local PostgreSQL data (destructive):

```bash
docker compose down -v
```
