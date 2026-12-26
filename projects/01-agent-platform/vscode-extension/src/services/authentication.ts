import * as vscode from "vscode";

const SECRET_KEY = "agentPlatform.accessToken";

export class AuthenticationService {
  constructor(private readonly secrets: vscode.SecretStorage) {}

  async setToken(): Promise<void> {
    const token = await vscode.window.showInputBox({
      title: "Agent Platform Access Token",
      prompt: "Paste a short-lived access token",
      password: true,
      ignoreFocusOut: true,
      validateInput: value =>
        value.trim().length > 0 ? undefined : "Token is required"
    });

    if (!token) {
      return;
    }

    await this.secrets.store(SECRET_KEY, token.trim());
    vscode.window.showInformationMessage("Agent Platform token stored securely.");
  }

  async getToken(): Promise<string> {
    const token = await this.secrets.get(SECRET_KEY);

    if (!token) {
      throw new Error(
        "No access token configured. Run Agent Platform: Set Access Token."
      );
    }

    return token;
  }

  async clearToken(): Promise<void> {
    await this.secrets.delete(SECRET_KEY);
  }
}