// Runs guard.py's self test cases through core.mjs and reports any case where they disagree.
//   node guard/parity.mjs
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
process.env.AGENT_KIT_POLICY ??= join(here, "policy.json");
const { evaluate } = await import("./core.mjs");

const cases = JSON.parse(execFileSync("python3", ["-I", join(here, "guard.py"), "--cases"], { encoding: "utf8" }));
let failures = 0;
for (const [tool, input, expected] of cases) {
  const got = evaluate(tool, input).decision;
  if (got !== expected) {
    failures++;
    console.log(`FAIL ${tool} ${JSON.stringify(input).slice(0, 70)} -> ${got} (expected ${expected})`);
  }
}
console.log(`${cases.length - failures}/${cases.length} match`);
process.exit(failures ? 1 : 0);
