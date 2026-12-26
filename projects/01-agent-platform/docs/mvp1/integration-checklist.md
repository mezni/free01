# MVP1 Integration Checklist

Status as of the reviewed archive. `[x]` implemented in the current control-plane path; `[~]` partial/scaffolding; `[ ]` not implemented or not verified.

## Control plane
- [x] JWT validation checks issuer, audience, expiry, and signing key.
- [x] Tenant membership is resolved from persistence.
- [x] Agent access is checked at execution submission.
- [ ] Agent access is checked again by the worker.
- [x] Published agent versions are immutable through the registry repository.

## Execution
- [x] Execution and outbox records are committed atomically by the submission API.
- [ ] Worker claims are concurrency-safe in the running worker implementation.
- [ ] Duplicate messages are proven not to execute an operation twice.
- [x] Execution domain transitions validate queued/running/terminal states.
- [ ] Worker retries cannot overwrite terminal state in an operational worker.
- [ ] PostgreSQL worker consumes the outbox.

## Hooks
- [~] Hook contracts and trusted in-process registry exist.
- [ ] Hook references are validated and persisted atomically during publication.
- [x] Hook implementations are platform-owned, not supplied by agent definitions.
- [ ] Hook authorization/policy failures are fully integrated with the worker.
- [ ] After-execution hooks are proven to run when runtime execution fails.

## Tools
- [x] Agent tool requirements are separate from permission grants.
- [~] In-memory authorization checks exact tenant/agent/action/resource scope.
- [ ] Persistent tool grants are connected to the runtime.
- [ ] Grant revocation is rechecked by the worker immediately before each call.
- [ ] Credentials are resolved only after authorization in a fully wired gateway.
- [ ] All runtime tool operations pass through the Tool Gateway.
- [~] Adapter stubs exist; production GitHub/MCP/REST integrations are not wired.

## Secrets
- [x] Definitions store secret references, not secret values.
- [ ] Secret access is persisted in an audit log.
- [ ] Credentials are never exposed to agent code or an LLM through the runtime.
- [ ] Credential rotation is verified end to end.

## Observability
- [ ] API and worker share trace context in a running deployment.
- [~] Execution-event schema and trace concepts exist; writer/query integration is incomplete.
- [ ] Tool authorization decisions are persisted and queryable.
- [ ] Sensitive payload redaction is proven across all sinks.
- [ ] Portal trace access is tenant-authorized.

## Developer experience
- [x] Python SDK registration/version/publication and execution request contracts are unit tested.
- [~] VS Code extension supports local manual token storage and request submission.
- [~] Execution status endpoint is available; no worker advances the status yet.
- [ ] Trace links open a functional execution detail view.
