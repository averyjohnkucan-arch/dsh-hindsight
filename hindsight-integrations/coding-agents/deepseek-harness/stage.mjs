// Usage: node deepseek-harness/stage.mjs <new-directory> after npm ci && npm run build.
import { copyFileSync, cpSync, mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const integration = dirname(here);
const target = process.argv[2];
if (!target) throw new Error("Pass a new staging directory.");
const output = resolve(target);
mkdirSync(output);
mkdirSync(join(output, "dist"));
for (const file of ["README.md", "package.json", "cordis.patch.yml", "server.py"]) {
  copyFileSync(join(here, file), join(output, file));
}
for (const module of ["dsh", "deepen", "daemon-start", "survey-supervisor", "mcp-server"]) {
  copyFileSync(join(integration, "dist", module + ".js"), join(output, "dist", module + ".js"));
}
cpSync(join(here, "profiles"), join(output, "profiles"), { recursive: true });
cpSync(join(integration, "skill"), join(output, "skill"), { recursive: true });
copyFileSync(resolve(integration, "../..", "LICENSE"), join(output, "LICENSE"));
