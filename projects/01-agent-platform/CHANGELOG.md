# Changelog

## 2026-12-25 — Repository review and local queue-demo stabilization

- Restored the missing `uv` workspace and package metadata for the backend and SDK.
- Added local environment templates and corrected Docker Compose service wiring for PostgreSQL, migrations, API, and portal.
- Replaced the invalid Alembic revision graph with a fresh-database baseline and asynchronous PostgreSQL migration environment.
- Fixed execution domain defaults, persistence mapping, idempotency fingerprint storage, API submission/status routes, and transactional outbox insertion.
- Tightened tool grant authorization to exact tenant/agent/action/resource scope with deny-by-default empty scopes.
- Repaired the frontend Vite entry point and VS Code extension bundler/registration/publish request shapes.
- Added review findings, current architecture state, installation guide, and an honest local demo runbook.

### Verification limits

The Python SDK tests and targeted backend tests pass in the review environment. Full backend tests, frontend/VS Code builds, and Docker startup could not be fully verified because the environment lacked required Python/Node dependencies and network/Docker access. See [`docs/REVIEW.md`](docs/REVIEW.md).
