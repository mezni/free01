export interface AgentSummary {
  id: string;
  name: string;
  slug: string;
  status: string;
  published_version_id?: string | null;
}

export interface AgentRegistrationResponse {
  id: string;
  name: string;
  slug: string;
}

export interface AgentVersionResponse {
  id: string;
  agent_id: string;
  version: string;
  status: string;
}

export interface ExecutionResponse {
  execution_id: string;
  trace_id: string;
  agent_id: string;
  agent_version_id: string;
  status: string;
}

export interface ExecutionStatusResponse {
  execution_id: string;
  trace_id: string;
  status: string;
  result?: Record<string, unknown> | null;
  error_code?: string | null;
}