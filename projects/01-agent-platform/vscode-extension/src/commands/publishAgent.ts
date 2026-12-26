import * as vscode from "vscode";
import { PlatformClient } from "../services/platformClient";

export async function publishAgent(client: PlatformClient): Promise<void> {
  const agentId = await vscode.window.showInputBox({
    title: "Publish Agent",
    prompt: "Enter the registered agent UUID",
    ignoreFocusOut: true
  });
  if (!agentId) return;

  const versionId = await vscode.window.showInputBox({
    title: "Publish Agent Version",
    prompt: "Enter the draft version UUID",
    ignoreFocusOut: true
  });
  if (!versionId) return;

  const confirmation = await vscode.window.showWarningMessage(
    "Publishing creates an immutable agent version. Continue?",
    { modal: true },
    "Publish"
  );
  if (confirmation !== "Publish") return;

  await client.publishAgent(agentId, versionId);
  vscode.window.showInformationMessage(`Published agent version ${versionId}.`);
}
