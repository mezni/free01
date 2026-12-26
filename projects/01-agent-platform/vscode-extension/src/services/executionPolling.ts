import * as vscode from "vscode";

import { getConfig } from "../config";
import { ExecutionStatusResponse } from "../types/platform";
import { PlatformClient } from "./platformClient";

const TERMINAL_STATES = new Set([
  "succeeded",
  "failed",
  "cancelled",
  "timed_out"
]);

export async function waitForExecution(
  client: PlatformClient,
  executionId: string,
  cancellation: vscode.CancellationToken
): Promise<ExecutionStatusResponse> {
  const interval = getConfig().pollIntervalMs;

  while (!cancellation.isCancellationRequested) {
    const status = await client.getExecution(executionId);

    if (TERMINAL_STATES.has(status.status.toLowerCase())) {
      return status;
    }

    await new Promise<void>((resolve, reject) => {
      let subscription: vscode.Disposable | undefined;
      const timer = setTimeout(() => {
        subscription?.dispose();
        resolve();
      }, interval);

      subscription = cancellation.onCancellationRequested(() => {
        clearTimeout(timer);
        subscription?.dispose();
        reject(new Error("Execution monitoring cancelled."));
      });
    });
  }

  throw new Error("Execution monitoring cancelled.");
}