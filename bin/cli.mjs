#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const pyScript = resolve(__dirname, "..", "shopify_seo_mcp.py");
const args = process.argv.slice(2);

const candidates = process.platform === "win32"
  ? [["python", [pyScript, ...args]], ["py", ["-3", pyScript, ...args]], ["python3", [pyScript, ...args]]]
  : [["python3", [pyScript, ...args]], ["python", [pyScript, ...args]]];

for (const [cmd, cmdArgs] of candidates) {
  const probe = spawnSync(cmd, ["--version"], { stdio: "ignore" });
  if (probe.status === 0 && !probe.error) {
    const res = spawnSync(cmd, cmdArgs, { stdio: "inherit", env: process.env });
    process.exit(res.status ?? 0);
  }
}

console.error(
  "Error: Python 3.10+ is required to run shopify-price-ai-seo-mcp (or run with uvx: `uvx git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp`)."
);
process.exit(1);
