// Agent Kit non-blocking pre-flight hints and long-session hygiene for Pi.
// Grounded in 2026-12-03 Pi insights:
//  - Inline multi-line bash/python in codemode template literals -> SyntaxError parse failures.
//  - Unexcluded .git/ scans or bulk env dumps -> avoidable guard collisions.
//  - Long blocking commands (>120s) -> codemode/swarm timeouts (offer pi-async).
//  - Marathon sessions (>100 tool calls) -> prompt-cache inflation (nudge /compact + /model).
//
// Strictly non-blocking: emits UI advisories and one static prompt section; never alters security policy.
// Opt-out: PI_PREFLIGHT_HINTS=0.
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

export const COMPACT_THRESHOLD = 100;
export const SECTION = "agent_kit_preflight";

export const GUIDELINE =
  "Preflight hygiene: use `rg -g '!.git'` for repo searches and `pi-credprobe` instead of dumping `env`. " +
  "Write multi-line shell or Python to a temp file with `tools.write` before running `tools.bash` (never embed unescaped backticks or ${} in codemode template literals). " +
  "Cap inline commands at `timeout 120`, or detach longer runs with `pi-async start --label <name> -- <cmd>` and poll `pi-async status`/`tail`. " +
  "Run `pi-models-doctor` when diagnosing provider 401/402/404/timeout failures.";

const MULTILINE_TEMPLATE_BASH_RE = /tools\.bash\s*\(\s*\{\s*command\s*:\s*`[\s\S]*?\n[\s\S]*?`/;
const HEREDOC_INLINE_RE = /<<\s*['"]?[A-Z0-9_]+['"]?/;
const UNEXCLUDED_GIT_RE = /\b(?:rg|grep|find)\b[^\n]*\B\.git(?:\/|\b)/;
const EXCLUDED_GIT_RE = /--exclude-dir[\s=]+\.?git|-g\s+['"]?!\.git|-not\s+-path[^\n]*\.git|-path\s+['"]?\.?\/?\.git['"]?\s+-prune/;
const BULK_ENV_RE = /(?:^|[;&|]\s*)(?:env|printenv|export\s+-p)(?:\s*$|\s*[|;&>])/;
const LONG_RUNNER_RE = /\b(?:pi-swarm|scripts\/verify|bun\s+run\s+verify|cargo\s+test|cargo\s+build)\b/;
const TIMEOUT_OVER_120_RE = /\b(?:g?timeout)\s+(?:-[a-zA-Z]+\s+\S+\s+)*(\d+)\b/;

export interface PreflightHint {
  id: "multiline_bash_in_codemode" | "unexcluded_git_scan" | "bulk_env_dump" | "long_command_async";
  message: string;
}

/** Pure analyzer: inspect a tool call input and return non-blocking pre-flight hints. */
export function analyzeToolCall(toolName: string, input: Record<string, unknown> | undefined): PreflightHint[] {
  const hints: PreflightHint[] = [];
  if (!input) return hints;

  if (toolName === "codemode") {
    const code = typeof input.code === "string" ? input.code : "";
    if (MULTILINE_TEMPLATE_BASH_RE.test(code) || HEREDOC_INLINE_RE.test(code)) {
      hints.push({
        id: "multiline_bash_in_codemode",
        message: "Preflight hint: inline multi-line bash/heredoc in codemode risks JS quoting SyntaxError. Prefer tools.write(tempScript) + tools.bash({ command: 'bash <file>' }).",
      });
    }
    if (UNEXCLUDED_GIT_RE.test(code) && !EXCLUDED_GIT_RE.test(code)) {
      hints.push({
        id: "unexcluded_git_scan",
        message: "Preflight hint: command references .git/ without an exclusion flag. Use rg -g '!.git' or find -path './.git' -prune.",
      });
    }
    if (BULK_ENV_RE.test(code)) {
      hints.push({
        id: "bulk_env_dump",
        message: "Preflight hint: bulk env/printenv triggers the credential guard. Use pi-credprobe env NAME or pi-credprobe env --match TEXT.",
      });
    }
    const tMatch = TIMEOUT_OVER_120_RE.exec(code);
    const over120 = tMatch ? Number(tMatch[1]) > 120 : false;
    if ((LONG_RUNNER_RE.test(code) || over120) && !/\bpi-async\b/.test(code)) {
      hints.push({
        id: "long_command_async",
        message: "Preflight hint: command may exceed 120s. Consider detaching with `pi-async start --label <name> -- <cmd>` and polling `pi-async status`/`tail`.",
      });
    }
    return hints;
  }

  if (toolName === "bash") {
    const cmd = typeof input.command === "string" ? input.command : "";
    if (UNEXCLUDED_GIT_RE.test(cmd) && !EXCLUDED_GIT_RE.test(cmd)) {
      hints.push({
        id: "unexcluded_git_scan",
        message: "Preflight hint: search touches .git/ without exclusion. Use rg -g '!.git' or find -path './.git' -prune.",
      });
    }
    if (BULK_ENV_RE.test(cmd)) {
      hints.push({
        id: "bulk_env_dump",
        message: "Preflight hint: bulk env/printenv triggers the credential guard. Use pi-credprobe env NAME.",
      });
    }
    const tMatch = TIMEOUT_OVER_120_RE.exec(cmd);
    const over120 = tMatch ? Number(tMatch[1]) > 120 : false;
    if ((LONG_RUNNER_RE.test(cmd) || over120) && !/\bpi-async\b/.test(cmd)) {
      hints.push({
        id: "long_command_async",
        message: "Preflight hint: command may exceed 120s. Detach with `pi-async start --label <name> -- <cmd>` and poll `pi-async status`/`tail`.",
      });
    }
  }

  return hints;
}

export default function (pi: ExtensionAPI) {
  if (process.env.PI_PREFLIGHT_HINTS === "0") return;

  let toolCallCount = 0;
  let lastCompactNudgeAt = 0;
  const threshold = (() => {
    const n = Number(process.env.PI_COMPACT_NUDGE_CALLS);
    return Number.isFinite(n) && n > 0 ? n : COMPACT_THRESHOLD;
  })();

  pi.on("session_start", () => {
    toolCallCount = 0;
    lastCompactNudgeAt = 0;
  });

  pi.on("before_agent_start", (event) => {
    const opts = event.systemPromptOptions;
    if (!opts) return;
    opts.sections ??= {};
    opts.sections[SECTION] = GUIDELINE;
  });

  pi.on("tool_call", (event, ctx) => {
    toolCallCount += 1;
    const hints = analyzeToolCall(event.toolName, event.input as Record<string, unknown> | undefined);
    if (ctx.hasUI) {
      for (const h of hints) {
        ctx.ui.notify(h.message, "info");
      }
      if (toolCallCount >= threshold && toolCallCount - lastCompactNudgeAt >= threshold) {
        lastCompactNudgeAt = toolCallCount;
        ctx.ui.notify(
          "Session reached " + toolCallCount + " tool calls. Run /compact Keep only verified states, commit hashes, file paths, and open blockers (or /model azure-foundry/DeepSeek-V4.1-Flash-1017 for bulk read passes).",
          "warning",
        );
      }
    }
  });
}
