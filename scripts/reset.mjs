// npm run demo:reset — deletes the local database so fresh demo data is seeded on next start.
import { rmSync, existsSync } from "node:fs";
import { join } from "node:path";
import { backend } from "./lib.mjs";

const db = join(backend, "data", "app.db");
if (existsSync(db)) {
  rmSync(db);
  console.log("✓ Deleted backend/data/app.db. Fresh demo data loads on the next start.");
} else {
  console.log("Nothing to reset: backend/data/app.db doesn't exist yet.");
}
