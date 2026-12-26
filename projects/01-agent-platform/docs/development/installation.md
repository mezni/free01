# Installation and Local Development

These instructions target Linux (Ubuntu/Debian-style shell commands).

## 1. Prerequisites

Install the following tools:

- Python 3.12
- `uv`
- Node.js 22.18 or newer and npm
- Docker Engine and Docker Compose v2
- Git
- VS Code (only for extension development)

Check versions:

```bash
python3.12 --version
uv --version
node --version
npm --version
docker --version
docker compose version
```

## 2. Configure environment

From the repository root:

```bash
cp .env.example .env
```

`.env` is for local host-side commands. Docker Compose overrides `DATABASE_URL` to use the Compose service hostname `postgres`.

The sample PostgreSQL password is for local development only. Change it before exposing any service beyond localhost. Do not commit `.env`.

## 3. Install Python dependencies

```bash
uv lock
uv sync --all-packages --all-groups
```

This creates `uv.lock` for the current workspace and installs the backend, SDK, and development tools. Commit the generated lock file to source control after reviewing it.

Run the Python test suite:

```bash
uv run pytest
```

Run lint and formatting checks:

```bash
uv run ruff check backend sdk
uv run ruff format --check backend sdk
```

## 4. Install frontend dependencies

```bash
npm --prefix frontend ci
```

Run the portal locally (instead of using Docker):

```bash
npm --prefix frontend run dev
```

Build the portal:

```bash
npm --prefix frontend run build
```

## 5. Start the local platform shell

```bash
docker compose up --build -d
docker compose ps
```

Compose starts PostgreSQL, runs the initial Alembic migration, starts the FastAPI API, and starts the Vite portal.

Verify:

```bash
curl --fail http://localhost:8000/health/live
curl --fail http://localhost:8000/health/ready
```

Expected health responses contain `"status":"alive"` and `"status":"ready"` respectively.

Open:

- Portal: http://localhost:5173
- API Swagger: http://localhost:8000/docs
- API OpenAPI: http://localhost:8000/openapi.json

## 6. Database migrations

Compose applies migrations before starting the API. To inspect the current revision from the host:

```bash
uv run --package agent-platform-backend alembic -c backend/alembic.ini current
uv run --package agent-platform-backend alembic -c backend/alembic.ini history
```

To apply migrations manually when running the API outside Compose:

```bash
uv run --package agent-platform-backend alembic -c backend/alembic.ini upgrade head
```

## 7. Authentication configuration

The API's protected routes require a JWT issued by an OIDC provider. This repository does **not** include a configured identity provider, realm export, demo user, or local signing key. Configure these values to match an existing OIDC provider before calling protected endpoints:

- `OIDC_ISSUER`
- `OIDC_AUDIENCE`
- `OIDC_JWKS_URL`

The caller must also exist in the platform's `users`, `tenants`, and `tenant_memberships` tables. Do not disable authentication as a shortcut for a demo.

## 8. VS Code extension development

The extension source is in `vscode-extension/`.

```bash
cd vscode-extension
npm ci
npm run check-types
npm run compile
```

Open the `vscode-extension` directory in VS Code and press `F5` to start an Extension Development Host. Configure `agentPlatform.baseUrl`, `agentPlatform.portalUrl`, and `agentPlatform.tenantId`, then use **Agent Platform: Set Access Token**.

The extension's registration command expects a JSON file with this shape:

```json
{
  "name": "Example Agent",
  "description": "Example agent definition",
  "version": "1.0.0",
  "definition": {
    "runtime": { "language": "python", "implementation": "platform-owned" },
    "tools": [],
    "hooks": []
  }
}
```

The API can accept an authorized execution and persist it as `queued`, but the worker is not wired to process it. The VS Code run command reports the queued execution ID and does not claim to monitor a completed execution or open a trace. See [REVIEW.md](../REVIEW.md).

## 9. Stop and reset

Stop services while retaining database data:

```bash
docker compose down
```

Reset the local database (deletes all local data):

```bash
docker compose down -v
```
