import * as vscode from "vscode";

import { getConfig } from "../config";
import {
  AgentRegistrationResponse,
  AgentVersionResponse,
  ExecutionResponse,
  ExecutionStatusResponse,
} from "../types/platform";
import { AuthenticationService } from "./authentication";

export class PlatformClient {
  constructor(private readonly auth: AuthenticationService) {}

  private async request<T>(
    path: string,
    options: RequestInit = {}
  ): Promise<T> {
    const config = getConfig();
    const token = await this.auth.getToken();

    if (!config.baseUrl || !config.tenantId) {
      throw new Error(
        "Configure agentPlatform.baseUrl and agentPlatform.tenantId."
      );
    }

    const headers = new Headers(options.headers);
    headers.set("Authorization", `Bearer ${token}`);
    headers.set("X-Tenant-ID", config.tenantId);

    if (options.body && !headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }

    const response = await fetch(`${config.baseUrl}${path}`, {
      ...options,
      headers,
      redirect: "error",
      signal: AbortSignal.timeout(30_000)
    });

    if (!response.ok) {
      const safeMessages: Record<number, string> = {
        401: "Authentication failed. Set a valid access token.",
        403: "You are not authorized to perform this operation.",
        404: "The requested platform resource was not found.",
        409: "The operation conflicts with the current resource state.",
        422: "The platform rejected the submitted data."
      };

      throw new Error(
        safeMessages[response.status] ??
        `Agent Platform request failed (HTTP ${response.status}).`
      );
    }

    if (response.status === 204) {
      return undefined as T;
    }

    return (await response.json()) as T;
  }

  registerAgent(name: string, description = ""): Promise<AgentRegistrationResponse> {
    return this.request("/api/v1/agents", {
      method: "POST",
      body: JSON.stringify({ name, description })
    });
  }

  createVersion(
    agentId: string,
    version: string,
    definition: Record<string, unknown>
  ): Promise<AgentVersionResponse> {
    return this.request(`/api/v1/agents/${encodeURIComponent(agentId)}/versions`, {
      method: "POST",
      body: JSON.stringify({ version, definition })
    });
  }

  publishAgent(agentId: string, versionId: string): Promise<unknown> {
    return this.request(
      `/api/v1/agents/${encodeURIComponent(agentId)}/publish`,
      { method: "POST", body: JSON.stringify({ version_id: versionId }) }
    );
  }

  submitExecution(
    agentId: string,
    versionId: string,
    input: Record<string, unknown>,
    idempotencyKey: string
  ): Promise<ExecutionResponse> {
    return this.request(
      `/api/v1/agents/${encodeURIComponent(agentId)}/executions`,
      {
        method: "POST",
        headers: { "Idempotency-Key": idempotencyKey },
        body: JSON.stringify({
          version_id: versionId,
          input
        })
      }
    );
  }

  getExecution(executionId: string): Promise<ExecutionStatusResponse> {
    return this.request(
      `/api/v1/executions/${encodeURIComponent(executionId)}`
    );
  }
}