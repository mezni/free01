# Demo Scripts

The original demo scripts in the uploaded archive were not safe to run: they used an in-memory SQLite database, referenced nonexistent ORM fields, generated placeholder UUIDs, and printed a definition instead of registering it through the API. They are not represented as a working seed process in this reviewed archive.

Use the verified-scope instructions in [`docs/demo/demo-scenario.md`](../../docs/demo/demo-scenario.md). The current runnable demo is limited to starting the local platform shell, checking PostgreSQL/API health, opening Swagger and viewing the static portal. A complete authenticated agent execution and GitHub PR demo remains blocked; see [`docs/REVIEW.md`](../../docs/REVIEW.md).

For the local shell health check after Compose is up:

```bash
make demo-smoke
```
