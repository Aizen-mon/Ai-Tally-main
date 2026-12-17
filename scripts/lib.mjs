// Shared helpers for the setup/dev/reset scripts. Plain Node so they work on
// Windows, macOS and Linux without extra tools.
import { existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

export const root = join(dirname(fileURLToPath(import.meta.url)), "..");
export const backend = join(root, "backend");
export const venv = join(backend, ".venv");
export const isWin = process.platform === "win32";

export const venvPython = () =>
  isWin ? join(venv, "Scripts", "python.exe") : join(venv, "bin", "python");

/** Finds a system Python 3.10+ to create the virtualenv with. */
export function findSystemPython() {
  const candidates = isWin
    ? [
        ["py", ["-3"]],
        ["python", []],
        ["python3", []],
      ]
    : [
        ["python3", []],
        ["python", []],
      ];
  for (const [cmd, pre] of candidates) {
    const r = spawnSync(cmd, [...pre, "-c", "import sys; print(sys.version_info[:2] >= (3, 10))"], {
      encoding: "utf8",
    });
    if (r.status === 0 && r.stdout.trim() === "True") return [cmd, pre];
  }
  return null;
}

export const hasVenv = () => existsSync(venvPython());

export function run(cmd, args, opts = {}) {
  const r = spawnSync(cmd, args, { stdio: "inherit", ...opts });
  if (r.status !== 0) {
    console.error(`\n✗ Command failed: ${cmd} ${args.join(" ")}`);
    process.exit(r.status ?? 1);
  }
}
