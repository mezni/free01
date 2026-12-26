schema_version: "1.0"

agent:
  name: "billing-assistant"
  description: "Assists developers with billing application tasks."

runtime:
  type: "python"
  entrypoint: "billing_agent:create_agent"

model:
  provider: "openai"
  model: "configured-model-reference"
  temperature: 0

tools:
  - name: "github.pull_request.read"
    required: true

hooks:
  before_execution: []
  after_execution: []

security:
  required_permissions:
    - "agent.execute"
  secret_references:
    - "billing-agent-api-key"
