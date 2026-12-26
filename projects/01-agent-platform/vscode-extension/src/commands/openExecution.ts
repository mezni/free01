import * as vscode from "vscode";

export async function openExecution(): Promise<void> {
  const executionId = await vscode.window.showInputBox({
    title: "Open Execution",
    prompt: "Enter an execution UUID to copy it for status lookup",
    ignoreFocusOut: true
  });
  if (!executionId) return;

  await vscode.env.clipboard.writeText(executionId);
  vscode.window.showInformationMessage(
    "Execution ID copied. The trace viewer is not implemented in this build; query GET /api/v1/executions/{execution_id} for status."
  );
}
