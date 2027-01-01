from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INSTALLER = ROOT / "scripts" / "install_development_standard.py"


class StandardInstallerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source"
        self.target = self.root / "target"
        self.source.mkdir()
        self.target.mkdir()
        shutil.copytree(ROOT / "development-standard", self.source / "development-standard")
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.revision = self.commit("initial")

    def git(self, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(self.source), *args], text=True, stderr=subprocess.STDOUT
        ).strip()

    def commit(self, message: str) -> str:
        self.git("add", "development-standard")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def run_installer(
        self, revision: str | None = None, *, apply: bool = False, confirm: bool = False
    ):
        command = [
            sys.executable,
            str(INSTALLER),
            "--source",
            str(self.source),
            "--revision",
            revision or self.revision,
            "--target",
            str(self.target),
        ]
        if apply:
            command.append("--apply")
        if confirm:
            command.append("--confirm-local-rules")
        return subprocess.run(command, capture_output=True, text=True, check=False)

    def test_preview_apply_repeat_and_preserve_existing_instructions(self) -> None:
        original = b"# Local rules\r\nKeep these rules.\r\n"
        (self.target / "AGENTS.md").write_bytes(original)
        preview = self.run_installer()
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertTrue(json.loads(preview.stdout)["changes"])
        self.assertTrue(json.loads(preview.stdout)["warnings"])
        self.assertEqual(list(self.target.iterdir()), [self.target / "AGENTS.md"])
        self.assertEqual((self.target / "AGENTS.md").read_bytes(), original)
        self.assertNotEqual(self.run_installer(apply=True).returncode, 0)
        applied = self.run_installer(apply=True, confirm=True)
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertTrue((self.target / "AGENTS.md").read_bytes().startswith(original))
        repeat = self.run_installer(apply=True)
        self.assertEqual(repeat.returncode, 0, repeat.stderr)
        self.assertEqual(json.loads(repeat.stdout)["changes"], [])

    def test_pinned_source_ignores_working_tree_changes(self) -> None:
        source_file = self.source / "development-standard/v1/PLANNING.md"
        committed = source_file.read_bytes()
        source_file.write_text("uncommitted change", encoding="utf-8")
        result = self.run_installer(apply=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (self.target / ".development-standard/PLANNING.md").read_bytes(), committed
        )

    def test_edited_managed_content_and_marker_fail_without_writes(self) -> None:
        self.assertEqual(self.run_installer(apply=True).returncode, 0)
        managed = self.target / ".development-standard/PLANNING.md"
        managed.write_text("local edits", encoding="utf-8")
        state = (self.target / ".development-standard-state.json").read_bytes()
        result = self.run_installer(apply=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("modified", result.stderr)
        self.assertEqual(managed.read_text(encoding="utf-8"), "local edits")
        self.assertEqual((self.target / ".development-standard-state.json").read_bytes(), state)

    def test_unmanaged_destination_is_not_overwritten(self) -> None:
        destination = self.target / ".development-standard"
        destination.mkdir()
        (destination / "PLANNING.md").write_text("local", encoding="utf-8")
        result = self.run_installer(apply=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unmanaged destination", result.stderr)
        self.assertFalse((self.target / "AGENTS.md").exists())

    def test_preview_lists_all_managed_file_conflicts(self) -> None:
        self.assertEqual(self.run_installer(apply=True).returncode, 0)
        for name in ("PLANNING.md", "REVIEW.md"):
            (self.target / ".development-standard" / name).write_text("edited", encoding="utf-8")
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("PLANNING.md", result.stderr)
        self.assertIn("REVIEW.md", result.stderr)

    def test_edited_marked_section_is_not_overwritten(self) -> None:
        self.assertEqual(self.run_installer(apply=True).returncode, 0)
        agents = self.target / "AGENTS.md"
        agents.write_text(
            agents.read_text(encoding="utf-8").replace("Shared development", "Edited")
        )
        before = agents.read_bytes()
        result = self.run_installer(apply=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("section missing or modified", result.stderr)
        self.assertEqual(agents.read_bytes(), before)

    def test_unknown_revision_is_rejected_before_writing(self) -> None:
        result = self.run_installer("a" * 40, apply=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_windows_checkout_line_endings_do_not_look_like_edits(self) -> None:
        self.assertEqual(self.run_installer(apply=True).returncode, 0)
        paths = list((self.target / ".development-standard").rglob("*.md"))
        paths.extend([self.target / "AGENTS.md", self.target / ".development-standard-state.json"])
        for path in paths:
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        result = self.run_installer(apply=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["changes"], [])

    def test_upgrade_and_rollback_to_pinned_revision(self) -> None:
        self.assertEqual(self.run_installer(apply=True).returncode, 0)
        path = self.source / "development-standard/v1/PLANNING.md"
        old = path.read_bytes()
        path.write_bytes(old + b"\nUpdated guidance.\n")
        newer = self.commit("upgrade")
        result = self.run_installer(newer, apply=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (self.target / ".development-standard/PLANNING.md").read_bytes(), path.read_bytes()
        )
        result = self.run_installer(self.revision, apply=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.target / ".development-standard/PLANNING.md").read_bytes(), old)

    def test_symlink_escape_is_rejected_when_supported(self) -> None:
        outside = self.root / "outside"
        outside.mkdir()
        try:
            os.symlink(outside, self.target / ".development-standard", target_is_directory=True)
        except OSError:
            self.skipTest("creating directory symlinks is unavailable")
        result = self.run_installer(apply=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("symlink", result.stderr)
        self.assertEqual(list(outside.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
