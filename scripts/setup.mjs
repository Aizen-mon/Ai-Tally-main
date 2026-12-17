// npm run setup — creates backend/.venv, installs Python packages and makes backend/.env.
import { copyFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { backend, findSystemPython, hasVenv, run, venv, venvPython } from "./lib.mjs";

if (!hasVenv()) {
  const py = findSystemPython();
  if (!py) {
    console.error(
      "✗ Python 3.10 or newer was not found. Install it from https://www.python.org/downloads/",
    );
    process.exit(1);
  }
  console.log("• Creating Python virtualenv in backend/.venv");
  run(py[0], [...py[1], "-m", "venv", venv]);
}

console.log("• Installing backend packages");
run(venvPython(), [
  "-m",
  "pip",
  "install",
  "--disable-pip-version-check",
  "-q",
  "-r",
  join(backend, "requirements.txt"),
]);

const env = join(backend, ".env");
if (!existsSync(env)) {
  copyFileSync(join(backend, ".env.example"), env);
  console.log("• Created backend/.env. Add your GEMINI_API_KEY there to enable AI features.");
}

console.log("\n✓ Setup done. Start everything with: npm run demo");
