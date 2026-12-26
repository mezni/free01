import esbuild from "esbuild";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";

const root = dirname(fileURLToPath(import.meta.url));
const watch = process.argv.includes("--watch");

const options = {
  entryPoints: [resolve(root, "src/extension.ts")],
  bundle: true,
  platform: "node",
  target: "node20",
  format: "cjs",
  outfile: resolve(root, "dist/extension.js"),
  external: ["vscode"],
  sourcemap: true,
  minify: false,
};

if (watch) {
  const context = await esbuild.context({ ...options, logLevel: "info" });
  await context.watch();
  console.log("Watching Agent Platform VS Code extension...");
} else {
  await esbuild.build({ ...options, logLevel: "info" });
}
