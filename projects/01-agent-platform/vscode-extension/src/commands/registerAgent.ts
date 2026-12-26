import * as vscode from "vscode";
import { PlatformClient } from "../services/platformClient";

interface AgentDefinitionFile {
  name: string;
  description?: string;
  version: string;
  definition: Record<string, unknown>;
  agent_id?: string;
  version_id?: string;
}

export async function registerAgent(client: PlatformClient): Promise<void> {
  const file = await vscode.window.showOpenDialog({
    canSelectMany: false,
    filters: { JSON: ["json"] },
    openLabel: "Register Agent Definition"
  });
  if (!file?.[0]) return;

  const bytes = await vscode.workspace.fs.readFile(file[0]);
  const declaration = JSON.parse(Buffer.from(bytes).toString("utf8")) as AgentDefinitionFile;
  if (!declaration.name || !declaration.version || !declaration.definition) {
    throw new Error("Definition file must contain name, version, and definition fields.");
  }

  const agent = await client.registerAgent(declaration.name, declaration.description ?? "");
  const version = await client.createVersion(agent.id, declaration.version, declaration.definition);
  const updated: AgentDefinitionFile = {
    ...declaration,
    agent_id: agent.id,
    version_id: version.id
  };
  await vscode.workspace.fs.writeFile(
    file[0],
    Buffer.from(`${JSON.stringify(updated, null, 2)}\n`, "utf8")
  );

  vscode.window.showInformationMessage(
    `Agent registered and version created: ${agent.name} (${agent.id}) / ${version.id}`
  );
}
