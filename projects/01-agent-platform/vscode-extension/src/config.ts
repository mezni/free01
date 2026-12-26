import * as vscode from "vscode";

export interface ExtensionConfig {
  baseUrl: string;
  portalUrl: string;
  tenantId: string;
  pollIntervalMs: number;
}

export function getConfig(): ExtensionConfig {
  const config = vscode.workspace.getConfiguration("agentPlatform");

  const baseUrl = config.get<string>("baseUrl", "").replace(/\/+$/, "");
  const portalUrl = config.get<string>("portalUrl", "").replace(/\/+$/, "");

  return {
    baseUrl,
    portalUrl,
    tenantId: config.get<string>("tenantId", ""),
    pollIntervalMs: config.get<number>("pollIntervalMs", 2000)
  };
}