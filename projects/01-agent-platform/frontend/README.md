# Agent Platform Portal Shell

The current React application is a static MVP1 visual shell. It does not yet connect to the API or display persisted agents, executions, events, or traces.

## Local development

From the repository root:

```bash
npm --prefix frontend ci
npm --prefix frontend run dev
```

Build and lint:

```bash
npm --prefix frontend run build
npm --prefix frontend run lint
```

The Vite dev server listens on `http://localhost:5173`. See [`docs/REVIEW.md`](../docs/REVIEW.md) for the current integration status.
