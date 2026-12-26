# Architecture Dependency Rules

1. Domain code must not import FastAPI or SQLAlchemy.
2. Application services depend on domain abstractions.
3. Infrastructure implements interfaces defined by inner layers.
4. API routes must remain thin.
5. Business logic must not live in API controllers.
6. Cross-module communication uses explicit interfaces.
7. SDK must not import backend internals.
8. Agent implementations cannot directly execute tools.
9. All tool calls must pass through the Tool Gateway.
10. Published agent versions are immutable.
11. Secrets must never be stored in agent YAML.
12. Every execution must have an execution ID and trace ID.

## Shared Kernel

The Shared Kernel contains only reusable domain and application abstractions.

### Domain

- Entities are identified by stable IDs.
- Value Objects are immutable.
- Aggregate Roots protect domain invariants.
- Aggregate Roots collect Domain Events.
- Domain code must not depend on application or infrastructure layers.
- Domain code must not import FastAPI, SQLAlchemy, Pydantic, or external providers.

### Application

- Commands represent requests to change state.
- Queries represent read-only requests.
- Application services orchestrate use cases.
- Repository interfaces are defined in the application layer.
- Unit of Work interfaces are defined in the application layer.
- Application code must not depend on infrastructure implementations.

### Infrastructure

- Implements application and domain-facing interfaces.
- Contains database repositories and persistence adapters.
- Must not contain business rules.

### Domain Events

- Events represent facts that have already happened.
- Events are recorded by Aggregate Roots.
- Event dispatch occurs after successful persistence.
- Event dispatch must not be assumed to be transactional until an outbox mechanism is implemented.
