#!/usr/bin/env python3
"""Deterministic read-only probe for harness-audit.

Benchmarks configured command hooks, measures always-loaded context footprint,
and aggregates 30-day session telemetry without dumping raw logs or secrets.
Zero third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

HARMLESS_BASH_PAYLOADS = tuple(
    json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})
    for cmd in ("echo ok", "git status", "ls -la")
)
BLOCK_MARKERS = ("(rule:", "permissiondecision", "blocked", "denied")
SINGLE_HOOK_WARN_MS = 30.0
CHAIN_WARN_MS = 50.0
MEMORY_MAX_BYTES = 4096
MEMORY_MAX_LINES = 40


def percentile(values: list[float], pct: float) -> float:
    """Return nearest-rank percentile for a non-empty list of floats."""
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, round((pct / 100.0) * (len(ordered) - 1))))
    return ordered[index]


def load_json_dict(path: Path) -> dict | None:
    """Read a JSON object from disk, returning None when missing or malformed."""
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def extract_bash_pretool_commands(settings: dict) -> list[str]:
    """Return PreToolUse shell hook commands that fire on Bash tool calls."""
    commands: list[str] = []
    entries = settings.get("hooks", {}).get("PreToolUse", [])
    if not isinstance(entries, list):
        return commands
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        matcher = str(entry.get("matcher", "*"))
        if matcher not in ("", "*") and "Bash" not in matcher.split("|"):
            continue
        for hook in entry.get("hooks", []):
            if isinstance(hook, dict) and hook.get("type") == "command" and isinstance(hook.get("command"), str):
                commands.append(hook["command"])
    return commands


def time_command(command: str, payloads: tuple[str, ...], runs: int) -> dict:
    """Warm up once, then measure wall-clock latency in ms across payloads."""
    timings: list[float] = []
    noisy = 0
    for idx in range(runs + 1):
        payload = payloads[idx % len(payloads)]
        start = time.perf_counter()
        proc = subprocess.run(
            ["/bin/sh", "-c", command],
            input=payload,
            text=True,
            capture_output=True,
            check=False,
            timeout=5,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        if idx == 0:
            continue
        if proc.returncode != 0:
            raise RuntimeError(f"hook exited {proc.returncode}")
        if proc.stdout.strip() or proc.stderr.strip():
            noisy += 1
        timings.append(elapsed_ms)
    return {
        "command": command,
        "runs": runs,
        "median_ms": round(statistics.median(timings), 1),
        "p95_ms": round(percentile(timings, 95), 1),
        "noisy_runs": noisy,
    }


def benchmark_hooks(settings_path: Path, runs: int) -> dict:
    """Benchmark all Bash PreToolUse command hooks and their combined chain."""
    settings = load_json_dict(settings_path)
    if settings is None:
        return {"settings": str(settings_path), "status": "missing_or_invalid", "hooks": []}
    commands = extract_bash_pretool_commands(settings)
    if not commands:
        return {"settings": str(settings_path), "status": "no_bash_hooks", "hooks": []}

    results: list[dict] = []
    warnings: list[str] = []
    for cmd in commands:
        try:
            row = time_command(cmd, HARMLESS_BASH_PAYLOADS, runs)
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            row = {"command": cmd, "error": str(exc)}
            warnings.append(f"hook failed: {cmd} ({exc})")
        else:
            if row["median_ms"] > SINGLE_HOOK_WARN_MS:
                warnings.append(f"hook median {row['median_ms']}ms > {SINGLE_HOOK_WARN_MS}ms: {cmd}")
            if row["noisy_runs"]:
                warnings.append(f"hook emitted output on {row['noisy_runs']}/{runs} harmless probes: {cmd}")
        results.append(row)

    chain_median = round(sum(r["median_ms"] for r in results if "median_ms" in r), 1)
    if chain_median > CHAIN_WARN_MS:
        warnings.append(f"PreToolUse chain sum {chain_median}ms > {CHAIN_WARN_MS}ms")
    return {
        "settings": str(settings_path),
        "status": "ok",
        "chain_median_ms": chain_median,
        "hooks": results,
        "warnings": warnings,
    }


def measure_file(path: Path) -> dict:
    """Measure byte count, line count, and rough token estimate for a text file."""
    if not path.is_file():
        return {"path": str(path), "present": False}
    raw = path.read_bytes()
    return {
        "path": str(path),
        "present": True,
        "bytes": len(raw),
        "lines": len(raw.splitlines()),
        "est_tokens": len(raw) // 4,
    }


def measure_context(home: Path) -> dict:
    """Measure always-loaded instruction files, skill count, and MCP server count."""
    targets = (
        home / ".agents" / "AGENTS.md",
        home / ".claude" / "CLAUDE.md",
        home / ".claude" / "memory" / "MEMORY.md",
        home / ".codex" / "AGENTS.md",
        home / ".config" / "opencode" / "AGENTS.md",
        home / ".pi" / "agent" / "AGENTS.md",
    )
    files = [measure_file(p) for p in targets if p.is_file()]
    warnings: list[str] = []
    memory_path = home / ".claude" / "memory" / "MEMORY.md"
    if memory_path.is_file():
        mem = measure_file(memory_path)
        if mem["bytes"] > MEMORY_MAX_BYTES or mem["lines"] > MEMORY_MAX_LINES:
            warnings.append(
                f"MEMORY.md exceeds budget ({mem['bytes']} bytes, {mem['lines']} lines; limit {MEMORY_MAX_BYTES} bytes / {MEMORY_MAX_LINES} lines)"
            )

    skills_dir = home / ".agents" / "skills"
    skill_count = 0
    if skills_dir.is_dir():
        skill_count = sum(1 for p in skills_dir.iterdir() if (p / "SKILL.md").is_file())

    mcp_servers: dict[str, int] = {}
    desktop_cfg = home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    if not desktop_cfg.is_file():
        desktop_cfg = home / ".config" / "Claude" / "claude_desktop_config.json"
    desktop = load_json_dict(desktop_cfg)
    if desktop and isinstance(desktop.get("mcpServers"), dict):
        mcp_servers["claude_desktop"] = len(desktop["mcpServers"])

    claude_json = load_json_dict(home / ".claude.json")
    if claude_json and isinstance(claude_json.get("mcpServers"), dict):
        mcp_servers["claude_cli"] = len(claude_json["mcpServers"])

    return {
        "instruction_files": files,
        "installed_skills": skill_count,
        "mcp_server_counts": mcp_servers,
        "warnings": warnings,
    }


def inside_git_repo(cwd: str, cache: dict[str, bool]) -> bool:
    """Check whether cwd lies inside a git working tree (cached per path)."""
    if cwd in cache:
        return cache[cwd]
    path = Path(cwd)
    found = False
    if path.exists():
        for candidate in (path, *path.parents):
            if (candidate / ".git").exists():
                found = True
                break
    cache[cwd] = found
    return found


def scan_telemetry(projects_dir: Path, days: int, top_n: int = 12) -> dict:
    """Aggregate main session JSONL telemetry over the last N days."""
    if not projects_dir.is_dir():
        return {"projects_dir": str(projects_dir), "status": "missing", "sessions": 0}

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    cutoff_ts = cutoff.timestamp()
    files = sorted(
        p for p in projects_dir.rglob("*.jsonl")
        if p.is_file() and "subagents" not in p.parts and p.stat().st_mtime >= cutoff_ts
    )
    tool_calls: Counter[str] = Counter()
    tool_errors: Counter[str] = Counter()
    non_git_sessions = 0
    hook_blocks = 0
    git_cache: dict[str, bool] = {}

    for path in files:
        id_to_tool: dict[str, str] = {}
        session_cwd: str | None = None
        with path.open(encoding="utf-8", errors="replace") as handle:
            for raw in handle:
                if '"tool_use"' not in raw and '"tool_result"' not in raw and '"cwd"' not in raw:
                    continue
                try:
                    rec = json.loads(raw)
                except ValueError:
                    continue
                if session_cwd is None and isinstance(rec.get("cwd"), str):
                    session_cwd = rec["cwd"]
                msg = rec.get("message")
                if not isinstance(msg, dict):
                    continue
                content = msg.get("content")
                if not isinstance(content, list):
                    continue
                for part in content:
                    if not isinstance(part, dict):
                        continue
                    ptype = part.get("type")
                    if ptype == "tool_use" and isinstance(part.get("name"), str):
                        name = part["name"]
                        tool_calls[name] += 1
                        if isinstance(part.get("id"), str):
                            id_to_tool[part["id"]] = name
                    elif ptype == "tool_result" and part.get("is_error") is True:
                        tid = part.get("tool_use_id")
                        name = id_to_tool.get(tid, "unknown") if isinstance(tid, str) else "unknown"
                        tool_errors[name] += 1
                        text = str(part.get("content", "")).lower()
                        if any(marker in text for marker in BLOCK_MARKERS):
                            hook_blocks += 1
        if session_cwd and not inside_git_repo(session_cwd, git_cache):
            non_git_sessions += 1

    ranked = [
        {
            "tool": name,
            "calls": calls,
            "errors": tool_errors[name],
            "error_pct": round((tool_errors[name] / calls) * 100.0, 1) if calls else 0.0,
        }
        for name, calls in tool_calls.most_common(top_n)
    ]
    return {
        "projects_dir": str(projects_dir),
        "status": "ok",
        "days": days,
        "sessions": len(files),
        "non_git_sessions": non_git_sessions,
        "hook_blocks": hook_blocks,
        "top_tools": ranked,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "mode",
        nargs="?",
        default="all",
        choices=("all", "hooks", "context", "telemetry"),
        help="which probe to run (default: all)",
    )
    parser.add_argument("--settings", type=Path, default=Path.home() / ".claude" / "settings.json")
    parser.add_argument("--projects", type=Path, default=Path.home() / ".claude" / "projects")
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--runs", type=int, default=10, help="warm runs per hook (default: 10)")
    parser.add_argument("--days", type=int, default=30, help="telemetry window in days (default: 30)")
    args = parser.parse_args(argv)

    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    report: dict[str, object] = {}
    if args.mode in ("all", "hooks"):
        report["hooks"] = benchmark_hooks(args.settings, max(1, args.runs))
    if args.mode in ("all", "context"):
        report["context"] = measure_context(args.home)
    if args.mode in ("all", "telemetry"):
        report["telemetry"] = scan_telemetry(args.projects, max(1, args.days))

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
