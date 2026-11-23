#!/usr/bin/env python3
"""Unit tests for scripts/check_skills.py."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from check_skills import validate_skills


def _write_valid_skill(root: Path, name: str = "demo-skill") -> Path:
    skill = root / name
    (skill / "references").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: Demo skill. Use when testing.\n---\n\n"
        "# Demo\n\nSee [guide](references/guide.md).\n",
        encoding="utf-8",
    )
    (skill / "references" / "guide.md").write_text("# Guide\n\nDetails.\n", encoding="utf-8")
    (skill / "evals.md").write_text(
        "# Evals\n\n## Must trigger\n- a\n\n## Must not trigger\n- b\n\n## Edge\n- c\n",
        encoding="utf-8",
    )
    return skill


class CheckSkillsTests(unittest.TestCase):
    def test_valid_skill_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir = Path(tmp) / "skills"
            _write_valid_skill(skills_dir)
            self.assertEqual(validate_skills(skills_dir, None), [])

    def test_extra_frontmatter_key_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir = Path(tmp) / "skills"
            skill = _write_valid_skill(skills_dir)
            (skill / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo.\nversion: 1\n---\n\n# Demo\n",
                encoding="utf-8",
            )
            errors = validate_skills(skills_dir, None)
            self.assertTrue(any("frontmatter keys" in e for e in errors), errors)

    def test_broken_link_and_orphan_reference_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir = Path(tmp) / "skills"
            skill = _write_valid_skill(skills_dir)
            (skill / "references" / "orphan.md").write_text("# Orphan\n", encoding="utf-8")
            (skill / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo.\n---\n\n"
                "See [missing](references/missing.md) and [guide](references/guide.md).\n",
                encoding="utf-8",
            )
            errors = validate_skills(skills_dir, None)
            self.assertTrue(any("broken link" in e for e in errors), errors)
            self.assertTrue(any("unreferenced markdown file" in e for e in errors), errors)

    def test_stale_reference_frontmatter_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir = Path(tmp) / "skills"
            skill = _write_valid_skill(skills_dir)
            (skill / "references" / "guide.md").write_text(
                "---\nname: old\ndescription: old\n---\n\n# Guide\n",
                encoding="utf-8",
            )
            errors = validate_skills(skills_dir, None)
            self.assertTrue(any("should not carry skill YAML frontmatter" in e for e in errors), errors)

    def test_ghost_skill_detected_and_ordinary_english_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir = Path(tmp) / "skills"
            skill = _write_valid_skill(skills_dir)
            (skill / "references" / "guide.md").write_text(
                "# Guide\n\nRun next step, then use spec-build.\n",
                encoding="utf-8",
            )
            errors = validate_skills(skills_dir, None)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("spec-build", errors[0])

    def test_missing_evals_section_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir = Path(tmp) / "skills"
            skill = _write_valid_skill(skills_dir)
            (skill / "evals.md").write_text("# Evals\n\n## Must trigger\n- a\n", encoding="utf-8")
            errors = validate_skills(skills_dir, None)
            self.assertTrue(any("Must not trigger" in e for e in errors), errors)

    def test_symlink_check_catches_missing_and_broken(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir = Path(tmp) / "skills"
            links_dir = Path(tmp) / "links"
            links_dir.mkdir()
            _write_valid_skill(skills_dir)
            (links_dir / "dangling").symlink_to(Path(tmp) / "does-not-exist")
            errors = validate_skills(skills_dir, links_dir)
            self.assertTrue(any("missing link" in e for e in errors), errors)
            self.assertTrue(any("broken symlink" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
