// npm run demo [-- extra vite args] — starts the Flask backend and the web app together. Ctrl+C stops both.
import { spawn } from "node:child_process";
import { join } from "node:path";
import { backend, hasVenv, root, venvPython } from "./lib.mjs";

if (!hasVenv()) {
  console.error("✗ Backend isn't set up yet. Run: npm run setup");
  process.exit(1);
}

const procs = [];
function start(name, color, cmd, args, cwd) {
  const p = spawn(cmd, args, { cwd, env: process.env });
  const tag = `\x1b[${color}m[${name}]\x1b[0m `;
  const pipe = (stream, out) =>
    stream.on("data", (d) =>
      d
        .toString()
        .split(/\r?\n/)
        .filter(Boolean)
        .forEach((line) => out.write(tag + line + "\n")),
    );
  pipe(p.stdout, process.stdout);
  pipe(p.stderr, process.stderr);
  p.on("exit", (code) => {
    console.log(`${tag}exited (${code ?? "signal"})`);
    stopAll(code ?? 0);
  });
  procs.push(p);
}

let stopping = false;
function stopAll(code) {
  if (stopping) return;
  stopping = true;
  for (const p of procs) if (p.exitCode === null) p.kill();
  setTimeout(() => process.exit(code), 300);
}
process.on("SIGINT", () => stopAll(0));
process.on("SIGTERM", () => stopAll(0));

start("api", "36", venvPython(), ["app.py"], backend);
start(
  "web",
  "35",
  process.execPath,
  [join(root, "node_modules", "vite", "bin", "vite.js"), "dev", ...process.argv.slice(2)],
  root,
);
console.log("Backend: http://127.0.0.1:5000  ·  Web app: see the [web] line below for its URL\n");
