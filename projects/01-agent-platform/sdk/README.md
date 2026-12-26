# Agent Platform SDK

## Installation

The SDK is a workspace member. From the repository root:

```bash
uv sync --all-packages --all-groups
```

For a separate consumer project, install the built SDK package from your approved package registry. Do not rely on an unverified public Git URL.

### Python Version Support

- **Supported:** Python 3.12 and 3.13 (via `requires-python = ">=3.12,<3.14"` in `pyproject.toml`)
- The SDK uses modern Python features (PEP 680, dataclasses with slots, etc.)

### Upgrading

```bash
uv pip install --upgrade agent-platform-sdk
```

---

## Authentication / Token-Provider Contract

The SDK uses a `TokenProvider` protocol to obtain access tokens for API requests.

### Provided Implementations

- **`StaticTokenProvider`** - For local development and testing.

  ```python
  from agent_platform_sdk import StaticTokenProvider

  provider = StaticTokenProvider("your-access-token")
  ```

- **`CallableTokenProvider`** - Integrate with an external OIDC authentication flow.

  ```python
  from agent_platform_sdk import CallableTokenProvider


  def get_token():
      # e.g., acquire from keychain, environment, or interactive login
      return "your-access-token"


  provider = CallableTokenProvider(callback=get_token)
  ```

### Protocol

```python
from agent_platform_sdk.auth import TokenProvider


class MyTokenProvider:
    async def get_token(self) -> str:
        """Return a valid access token."""
        ...
```

### Token Best Practices

- Never commit real access tokens to the repository.
- Use environment variables or a secrets manager for production tokens.
- The `StaticTokenProvider` is **not** suitable for production; use `CallableTokenProvider` with an OIDC-compliant flow.

---

## Tenant Context Configuration

Every API request includes the tenant context via the `X-Tenant-ID` header.

```python
from uuid import UUID
from agent_platform_sdk import (
    AgentPlatformClient,
    AgentPlatformConfig,
    StaticTokenProvider,
)

config = AgentPlatformConfig(
    base_url="http://localhost:8000",
    tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
)

client = AgentPlatformClient(
    config,
    StaticTokenProvider("test-token"),
)
```

The `AgentPlatformConfig` validates:

- `base_url` must use `http://` or `https://`
- `timeout_seconds` must be positive (default: 30.0)
- `tenant_id` is a required UUID

---

## Agent Definition

Agents are defined using the `AgentBuilder` SDK. The builder validates the definition and produces an `AgentDefinition` object.

### Minimal Definition

```python
from agent_platform_sdk import AgentBuilder

definition = AgentBuilder("my-agent", "A test agent").runtime("my_agent:create_agent").build()
```

### Full Definition with All Fields

```python
from agent_platform_sdk import AgentBuilder

definition = (
    AgentBuilder(
        name="billing-assistant",
        description="Assists developers with billing application tasks.",
    )
    .runtime("billing_agent:create_agent")
    .model(
        provider="openai",
        model="configured-model-reference",
        temperature=0,
    )
    .require_tool("github.pull_request.read")
    .require_tool("github.pull_request.create")
    .hooks(
        before_execution=("billing.validate_input",),
        after_execution=("billing.audit_result",),
    )
    .security(
        required_permissions=("agent.execute",),
        secret_references=("billing-agent-api-key",),
    )
    .build()
)
```

### Accessing Agent Properties

Since `AgentBuilder.build()` returns an `AgentDefinition`, access agent metadata via `.agent`:

```python
definition = (
    AgentBuilder("billing-assistant", "Support").runtime("billing_agent:create_agent").build()
)

# Correct access pattern:
agent_name = definition.agent.name  # "billing-assistant"
agent_description = definition.agent.description  # "Support"

# ❌ Do NOT access definition.name or definition.description directly
```

### Serializing for API Payload

```python
payload = definition.to_platform_payload()
# Returns: {"schema_version": "1.0", "agent": {"name": "...", "description": "..."},
#           "runtime": {"type": "python", "entrypoint": "..."}, ...}
```

---

## Registration / Version / Publication Example

```python
import asyncio
from uuid import UUID
from agent_platform_sdk import (
    AgentPlatformClient,
    AgentPlatformConfig,
    AgentBuilder,
    StaticTokenProvider,
)


async def main():
    config = AgentPlatformConfig(
        base_url="http://localhost:8000",
        tenant_id=UUID("11111111-1111-4111-8111-111111111111"),
    )

    async with AgentPlatformClient(
        config,
        StaticTokenProvider("oidc-token"),
    ) as client:
        # 1. Register agent
        result = await client.agents.register(
            name="billing-assistant",
            description="Billing support",
        )
        agent_id = result["id"]
        print(f"Registered agent: {agent_id}")

        # 2. Create version
        definition = (
            AgentBuilder("billing-assistant", "Billing support")
            .runtime("billing_agent:create_agent")
            .model(provider="openai", model="gpt-4", temperature=0)
            .require_tool("github.pull_request.read")
            .build()
        )
        version_result = await client.agents.create_version(
            agent_id=agent_id,
            version="1.0.0",
            definition=definition,
        )
        version_id = version_result["id"]
        print(f"Created version: {version_id}")

        # 3. Publish version
        await client.agents.publish(
            agent_id=agent_id,
            version_id=version_id,
        )
        print("Agent published successfully")

        # 4. Invoke execution
        result = await client.executions.invoke(
            agent_id=agent_id,
            version_id=version_id,
            input={"task": "process invoice"},
            idempotency_key="invoice-001",
        )
        print(f"Execution started: {result.execution_id}")


asyncio.run(main())
```

---

## Execution API

### Invocation

```python
from agent_platform_sdk import ExecutionResponse

result = await client.executions.invoke(
    agent_id=UUID("..."),
    version_id=UUID("..."),
    input={"key": "value"},
    idempotency_key="optional-key",
) -> ExecutionResponse
```

### `ExecutionResponse` Model

```python
from agent_platform_sdk import ExecutionResponse

# Fields:
# - execution_id: UUID
# - trace_id: UUID
# - agent_id: UUID
# - agent_version_id: UUID
# - status: str  (e.g., "completed", "failed", "running")
```

### Idempotency

- The `Idempotency-Key` header is optional.
- If provided, the SDK includes it in the request; the server ensures duplicate keys result in the same response.
- If omitted, no idempotency key is sent.

### Response Validation

- The SDK raises specific exceptions based on HTTP status codes (see Error Handling below).
- On success (2xx), the response is parsed into an `ExecutionResponse` model.
- The SDK validates the response structure and raises `ValidationError` if the schema mismatches.

---

## Error Handling

The SDK maps HTTP status codes to Python exceptions:

| Status | Exception | Meaning |
|--------|-----------|---------|
| **400** | `ValidationError` | Request validation failed (e.g., bad payload) |
| **401** | `AuthenticationError` | Missing or invalid authentication token |
| **403** | `AuthorizationError` | Insufficient permissions for the operation |
| **404** | `ResourceNotFoundError` | Agent, version, or execution not found |
| **409** | `ConflictError` | Duplicate grant, version conflict, etc. |
| **422** | `ValidationError` | Payload validation error (Pydantic) |
| **429** | `RateLimitError` | Too many requests; retry after header may be present |
| **>= 500** | `ServerError` | Agent Platform server error |

### Transport Errors

- **Timeout** (`httpx.TimeoutException`) → `TransportError` with message "Agent Platform request timed out"
- **Connection failure** (`httpx.RequestError`) → `TransportError` with message "Could not connect to Agent Platform"

### Example Error Handling

```python
from agent_platform_sdk import (
    AuthenticationError,
    AuthorizationError,
    RateLimitError,
    TransportError,
)

try:
    await client.agents.register(name="billing-assistant")
except AuthenticationError:
    print("Authentication failed - check your token")
except AuthorizationError:
    print("Insufficient permissions - check tenant and roles")
except RateLimitError:
    print("Rate limited - retry after backoff")
except TransportError:
    print("Network error - check connectivity")
```

---

## Security Considerations

- **Tokens:** Never hardcode access tokens in source code. Use environment variables or a secrets manager.
- **Tenant isolation:** The `X-Tenant-ID` header is set by the SDK and cannot be overridden by callers. This ensures request isolation.
- **Authorization:** The `Authorization: Bearer <token>` header is set by the SDK's token provider. Callers should not modify it.
- **Input validation:** Agent definitions are validated at build time (Pydantic). Runtime inputs should still be validated.
- **HTTPS:** Always use `https://` for `base_url` in production.
- **Timeouts:** Configure `timeout_seconds` in `AgentPlatformConfig` to avoid hanging requests.

---

## API Compatibility / Versioning Policy

### Semantic Versioning

The SDK follows semantic versioning (`MAJOR.MINOR.PATCH`). Backwards-incompatible changes are only introduced in major version bumps.

### Current Stability

- **Version:** 0.1.0
- **Status:** MVP (Minimum Viable Product)
- **Breaking changes** may occur between 0.x versions until 1.0.0 is released.

### Compatibility Guarantees (0.x series)

- **Added:** New fields, new methods, new enum values.
- **Changed:** Internal implementation details, error message text.
- **Removed:** None formally guaranteed until 1.0.0.

### Migration Guide

When moving between 0.x versions:

1. Review the changelog for breaking changes.
2. Update `requires-python` if needed (currently `>=3.12,<3.13`).
3. Update `AgentPlatformConfig` if new fields are added.
4. Update token provider implementations if the auth flow changes.

### Future Roadmap (toward 1.0.0)

- Pinned compatibility for Python 3.12+ only.
- Optional `httpx2` support (currently `>=0.28,<1.0`).
- Additional token provider integrations (e.g., Keycloak, OAuth2).
- More granular exception types for server error subtypes.

---

## Project Layout

```
sdk/
├── README.md          # This file
├── pyproject.toml
├── src/
│   └── agent_platform_sdk/
│       ├── __init__.py
│       ├── auth.py
│       ├── client.py
│       ├── config.py
│       ├── definitions/
│       │   ├── builder.py
│       │   └── models.py
│       ├── exceptions.py
│       ├── resources/
│       │   ├── agents.py
│       │   └── executions.py
│       └── transport/
│           └── http.py
└── tests/
    ├── test_client.py
    ├── test_definitions.py
    └── test_resources.py
```