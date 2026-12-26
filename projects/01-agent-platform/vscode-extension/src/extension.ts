import * as vscode from "vscode";
import { AuthenticationService } from "./services/authentication";
import { PlatformClient } from "./services/platformClient";
import { registerAgent } from "./commands/registerAgent";
import { publishAgent } from "./commands/publishAgent";
import { runAgent } from "./commands/runAgent";
import { openExecution } from "./commands/openExecution";

export function activate(context: vscode.ExtensionContext): void {
  const auth = new AuthenticationService(context.secrets);
  const client = new PlatformClient(auth);

  context.subscriptions.push(
    vscode.commands.registerCommand(
      "agentPlatform.setAccessToken",
      () => auth.setToken()
    ),
    vscode.commands.registerCommand(
      "agentPlatform.registerAgent",
      () => registerAgent(client)
    ),
    vscode.commands.registerCommand(
      "agentPlatform.publishAgent",
      () => publishAgent(client)
    ),
    vscode.commands.registerCommand(
      "agentPlatform.runAgent",
      () => runAgent(client)
    ),
    vscode.commands.registerCommand(
      "agentPlatform.openExecution",
      () => openExecution()
    )
  );

  context.subscriptions.push(
    vscode.commands.registerCommand(
      "agentPlatform.clearAccessToken",
      () => auth.clearToken()
    )
  );
}

export function deactivate(): void {}