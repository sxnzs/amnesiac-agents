"""Baseline agent-workflow metrics from Claude Code transcripts (JSONL)."""
import json
import re
import statistics
import sys
from datetime import datetime

WAIT_RE = re.compile(
    r"(\?\s*$|needs? you|say if|should i|do you want|want me to|your call|decisions? for you|"
    r"stay open for you|which one|pick one|ask(ing)? (you|me)|waiting on (you|owner))",
    re.I | re.M,
)
PUSH_RE = re.compile(r"\bgit\b[^\n]*\bpush\b|gh repo create[^\n]*--push")
COMMIT_RE = re.compile(r"\bgit\b[^\n]*\bcommit\b")
VERIFY_RE = re.compile(r"scripts/verify|check\.sh|config-check|codemode-check|kit check|pytest|node --test|ruff|shellcheck")
DENY_RE = re.compile(r"permission[^\n]{0,80}denied|was denied|requires approval|doesn't want to proceed|not allowed by", re.I)


def ts(e):
    return datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00"))


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")


def is_ask(e):
    if e.get("type") != "user" or e.get("isMeta") or e.get("isSidechain"):
        return False
    c = e.get("message", {}).get("content")
    if isinstance(c, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
        return False
    t = text_of(c).strip()
    return bool(t) and not t.startswith(("<command-", "<local-command", "<task-notification", "<system-reminder", "Caveat:"))


def analyze(path):
    events = []
    for line in open(path, encoding="utf-8"):
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "timestamp" in e:
            events.append(e)
    events.sort(key=ts)
    tool_cmd = {}
    asks = [i for i, e in enumerate(events) if is_ask(e)]
    turns = []
    for n, i in enumerate(asks):
        end = asks[n + 1] if n + 1 < len(asks) else len(events)
        seg = events[i:end]
        t0 = ts(events[i])
        first_commit = first_push = last_verify_ok = None
        denials = 0
        ask_tool = 0
        last_text = ""
        last_ts = t0
        for e in seg:
            msg = e.get("message", {})
            c = msg.get("content")
            if e.get("type") == "assistant" and isinstance(c, list):
                for b in c:
                    if b.get("type") == "tool_use":
                        cmd = (b.get("input") or {}).get("command") or ""
                        tool_cmd[b["id"]] = (b.get("name"), cmd)
                        if b.get("name") == "AskUserQuestion":
                            ask_tool += 1
                    if b.get("type") == "text" and b.get("text", "").strip():
                        last_text = b["text"]
                last_ts = ts(e)
            if e.get("type") == "user" and isinstance(c, list):
                for b in c:
                    if b.get("type") != "tool_result":
                        continue
                    name, cmd = tool_cmd.get(b.get("tool_use_id"), (None, ""))
                    body = b.get("content")
                    body = body if isinstance(body, str) else json.dumps(body)
                    if DENY_RE.search(body):
                        denials += 1
                    if b.get("is_error"):
                        continue
                    if cmd and COMMIT_RE.search(cmd) and first_commit is None:
                        first_commit = ts(e)
                    if cmd and PUSH_RE.search(cmd) and first_push is None:
                        first_push = ts(e)
                    if cmd and VERIFY_RE.search(cmd):
                        last_verify_ok = ts(e)
        final_para = last_text.strip().split("\n\n")[-1] if last_text else ""
        turns.append({
            "ask": text_of(events[i]["message"]["content"]).strip()[:90].replace("\n", " "),
            "start": t0.isoformat(timespec="minutes"),
            "turn_min": round((last_ts - t0).total_seconds() / 60, 1),
            "to_commit_min": round((first_commit - t0).total_seconds() / 60, 1) if first_commit else None,
            "to_push_min": round((first_push - t0).total_seconds() / 60, 1) if first_push else None,
            "verify_before_push": bool(first_push and last_verify_ok and last_verify_ok <= first_push),
            "ended_waiting": bool(WAIT_RE.search(final_para)) or ask_tool > 0,
            "denials": denials,
        })
    return turns


def main():
    all_turns = []
    for p in sys.argv[1:]:
        t = analyze(p)
        for x in t:
            x["session"] = p.rsplit("/", 1)[-1][:8]
        all_turns += t
    pushed = [t["to_push_min"] for t in all_turns if t["to_push_min"] is not None]
    committed = [t["to_commit_min"] for t in all_turns if t["to_commit_min"] is not None]
    med = lambda xs: round(statistics.median(xs), 1) if xs else None
    summary = {
        "sessions": len(sys.argv) - 1,
        "asks": len(all_turns),
        "asks_reaching_commit": len(committed),
        "asks_reaching_push": len(pushed),
        "median_ask_to_commit_min": med(committed),
        "median_ask_to_push_min": med(pushed),
        "p90_ask_to_push_min": round(sorted(pushed)[int(0.9 * (len(pushed) - 1))], 1) if pushed else None,
        "pushes_with_verify_before": sum(t["verify_before_push"] for t in all_turns),
        "median_turn_min": med([t["turn_min"] for t in all_turns]),
        "turns_ended_waiting_on_owner": sum(t["ended_waiting"] for t in all_turns),
        "permission_denials": sum(t["denials"] for t in all_turns),
    }
    print(json.dumps({"summary": summary, "turns": all_turns}, indent=1))


if __name__ == "__main__":
    main()
