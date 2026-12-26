import * as vscode from "vscode";
import { randomUUID } from "node:crypto";
import { PlatformClient } from "../services/platformClient";

interface AgentManifest {
  agent_id: string;
  version_id: string;
  name: string;
  input_example?: Record<string, unknown>;
}

async function readManifest(): Promise<AgentManifest> {
  const files = await vscode.workspace.findFiles(
    "agent-platform.json",
    "**/node_modules/**",
    1
  );
  if (files.length === 0) {
    throw new Error("No agent-platform.json found in the workspace.");
  }

  const bytes = await vscode.workspace.fs.readFile(files[0]);
  const manifest = JSON.parse(Buffer.from(bytes).toString("utf8")) as AgentManifest;
  if (!manifest.agent_id || !manifest.version_id || !manifest.name) {
    throw new Error(
      "Agent manifest has no registered agent/version IDs. Run Agent Platform: Register Agent first."
    );
  }
  return manifest;
}

export async function runAgent(client: PlatformClient): Promise<void> {
  const manifest = await readManifest();
  const inputText = await vscode.window.showInputBox({
    title: `Run ${manifest.name}`,
    prompt: "Enter execution input as a JSON object",
    value: JSON.stringify(manifest.input_example ?? {}),
    ignoreFocusOut: true,
    validateInput: (value) => {
      try {
        const parsed: unknown = JSON.parse(value);
        if (parsed === null || typeof parsed !== "object" || Array.isArray(parsed)) {
          return "Input must be a JSON object.";
        }
        return undefined;
      } catch {
        return "Enter valid JSON.";
      }
    }
  });
  if (!inputText) return;

  const input = JSON.parse(inputText) as Record<string, unknown>;
  const accepted = await vscode.window.withProgress(
    {
      location: vscode.ProgressLocation.Notification,
      title: "Submitting agent execution",
      cancellable: false
    },
    () => client.submitExecution(
      manifest.agent_id,
      manifest.version_id,
      input,
      randomUUID()
    )
  );

  const message =
    `Execution accepted (${accepted.status}): ${accepted.execution_id}. ` +
    "Worker processing and trace viewing are not enabled in this build.";
  const choice = await vscode.window.showInformationMessage(message, "Copy Execution ID");
  if (choice === "Copy Execution ID") {
    await vscode.env.clipboard.writeText(accepted.execution_id);
  }
}
