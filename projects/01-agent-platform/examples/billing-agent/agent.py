from agent_platform_sdk import AgentBuilder


def create_agent():
    return (
        AgentBuilder(
            name="Billing Assistant",
            description="Reviews billing changes and prepares a deterministic review summary.",
        )
        .runtime(entrypoint="platform.billing_invoice_review:execute")
        .require_tool("github.pull_request.read")
        .require_tool("github.pull_request.create")
        .hooks(
            before_execution=("billing.validate_invoice",),
            after_execution=("billing.sanitize_result",),
        )
        .security(required_permissions=("agent.execute",))
        .build()
    )


if __name__ == "__main__":
    print(create_agent().model_dump_json(indent=2))
