#!/usr/bin/env python3
"""Unit tests for harness-audit audit_probe.py."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from audit_probe import benchmark_hooks, measure_context, scan_telemetry

sys.dont_write_bytecode = True


class AuditProbeTests(unittest.TestCase):
    def test_benchmark_hooks_measures_silent_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = Path(tmp) / "settings.json"
            settings.write_text(
                json.dumps(
                    {
                        "hooks": {
                            "PreToolUse": [
                                {
                                    "matcher": "Bash",
                                    "hooks": [{"type": "command", "command": "/usr/bin/true"}],
                                }
                            ]
                        }
                    }
                ),
                encoding="utf-8",
            )
            result = benchmark_hooks(settings, runs=3)
            self.assertEqual(result["status"], "ok")
            self.assertEqual(len(result["hooks"]), 1)
            self.assertEqual(result["hooks"][0]["noisy_runs"], 0)
            self.assertGreaterEqual(result["hooks"][0]["median_ms"], 0.0)

    def test_benchmark_hooks_flags_noisy_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = Path(tmp) / "settings.json"
            settings.write_text(
                json.dumps(
                    {
                        "hooks": {
                            "PreToolUse": [
                                {
                                    "matcher": "*",
                                    "hooks": [{"type": "command", "command": "/bin/echo loud"}],
                                }
                            ]
                        }
                    }
                ),
                encoding="utf-8",
            )
            result = benchmark_hooks(settings, runs=2)
            self.assertEqual(result["hooks"][0]["noisy_runs"], 2)
            self.assertTrue(any("emitted output" in w for w in result["warnings"]))

    def test_measure_context_flags_oversized_memory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            mem = home / ".claude" / "memory" / "MEMORY.md"
            mem.parent.mkdir(parents=True)
            mem.write_text("line\n" * 45, encoding="utf-8")
            skill = home / ".agents" / "skills" / "demo" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("# demo\n", encoding="utf-8")

            result = measure_context(home)
            self.assertEqual(result["installed_skills"], 1)
            self.assertTrue(any("MEMORY.md exceeds budget" in w for w in result["warnings"]))

    def test_scan_telemetry_aggregates_and_skips_subagents_and_old_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git_dir = root / "repo"
            (git_dir / ".git").mkdir(parents=True)
            non_git_dir = root / "plain"
            non_git_dir.mkdir()
            projects = root / "projects"
            main_log = projects / "proj-a" / "s1.jsonl"
            main_log.parent.mkdir(parents=True)
            main_log.write_text(
                "\n".join(
                    [
                        json.dumps({"cwd": str(non_git_dir), "type": "user"}),
                        json.dumps(
                            {
                                "type": "assistant",
                                "message": {
                                    "content": [
                                        {"type": "tool_use", "id": "t1", "name": "Bash"},
                                        {"type": "tool_use", "id": "t2", "name": "Bash"},
                                    ]
                                },
                            }
                        ),
                        json.dumps(
                            {
                                "type": "user",
                                "message": {
                                    "content": [
                                        {
                                            "type": "tool_result",
                                            "tool_use_id": "t2",
                                            "is_error": True,
                                            "content": "Blocked by guard (rule: force-push)",
                                        }
                                    ]
                                },
                            }
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            sub_log = projects / "proj-a" / "subagents" / "sub.jsonl"
            sub_log.parent.mkdir(parents=True)
            sub_log.write_text(
                json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "s1", "name": "Read"}]}})
                + "\n",
                encoding="utf-8",
            )
            old_log = projects / "proj-a" / "old.jsonl"
            old_log.write_text(
                json.dumps({"cwd": str(git_dir), "type": "user"}) + "\n",
                encoding="utf-8",
            )
            old_mtime = 946684800
            os.utime(old_log, (old_mtime, old_mtime))

            result = scan_telemetry(projects, days=30)
            self.assertEqual(result["sessions"], 1)
            self.assertEqual(result["non_git_sessions"], 1)
            self.assertEqual(result["hook_blocks"], 1)
            self.assertEqual(result["top_tools"], [{"tool": "Bash", "calls": 2, "errors": 1, "error_pct": 50.0}])


if __name__ == "__main__":
    unittest.main()
