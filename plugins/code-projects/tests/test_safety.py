"""Regressions for what the review of the first build found."""

# ruff: noqa: INP001, PT009, S603

import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "acceptance"))

from support import Case

MEMORY_GIT = Path(__file__).parents[2] / "dreaming" / "scripts" / "memory_git.py"
# Assembled so that this file holds nothing a scanner would flag.
KEY = "AKIA" + "ABCDEFGHIJKLMNOP"


class SafetyTest(Case):
    """Nothing may leave the Mac without the review the user did."""

    def test_cleanup_does_not_count_as_a_review(self) -> None:
        """Excluding one directory in cleanup leaves backup refused."""
        self.write("-w-scratch/a.txt", "a")
        self.write("-w-client/b.txt", "b")
        self.init(review=False)
        self.ok("organise.py", "cleanup", "--exclude", "-w-scratch", "--yes")
        done = self.vault("backup")
        self.assertEqual(done.returncode, 1, done.stdout)

    def test_a_key_after_an_escaped_newline_is_found(self) -> None:
        """Transcripts hold newlines as two characters."""
        self.init()
        self.transcript("-w-alpha/s.jsonl", {"output": f"key:\n{KEY}"})
        done = self.vault("backup", "--include", "-w-alpha")
        self.assertEqual(done.returncode, 1, done.stdout)

    def test_a_directory_committed_by_hand_is_not_pushed(self) -> None:
        """The push check holds for commits the vault did not make."""
        self.init()
        self.write("-w-new/memory/a.md", "a")
        self.git(self.root, "add", "-A")
        self.git(self.root, "commit", "-q", "-m", "dream: apply")
        done = self.try_git("push", "origin", "HEAD")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("not reviewed", done.stderr)

    def test_the_global_ignore_file_hides_nothing(self) -> None:
        """Only the projects .gitignore excludes."""
        ignore = self.tmp / "global-ignore"
        ignore.write_text("*.md\n")
        self.init()
        self.git(self.root, "config", "core.excludesFile", str(ignore))
        self.write("-w-alpha/memory/a.md", "a")
        self.ok("vault.py", "backup", "--include", "-w-alpha")
        self.assertIn("-w-alpha/memory/a.md", self.tracked())

    def test_machines_are_listed_without_git_by_hand(self) -> None:
        """The import skill asks the importer."""
        self.init()
        self.write("-w-alpha/a.txt", "a")
        self.ok("vault.py", "backup", "--include", "-w-alpha", "--push")
        out = json.loads(self.ok("importer.py", "machines"))
        self.assertEqual(len(out["machines"]), 1)

    def test_a_committed_file_that_outgrew_the_limit_is_not_excluded(self) -> None:
        """Its old versions stay, so nothing asks to purge them."""
        path = self.write("-w-alpha/s.jsonl", "x\n")
        self.init()
        self.ok("vault.py", "backup")
        with path.open("r+b") as handle:
            handle.truncate(101 * 1024 * 1024)
        out = json.loads(self.ok("vault.py", "backup", "--ignore-large", "--push"))
        self.assertEqual(out["outdated_large_files"], ["-w-alpha/s.jsonl"])
        self.assertEqual(out["needs_purge"], [])

    def memory(self, *args: str) -> subprocess.CompletedProcess:
        """Run memory_git.py on a memory directory inside the repository."""
        return subprocess.run(
            [sys.executable, str(MEMORY_GIT), args[0], *args[1:]],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_revert_refuses_a_commit_that_is_no_pass(self) -> None:
        """A backup commit cannot be reverted through dream."""
        self.write("-w-alpha/s.jsonl", "x\n")
        self.write("-w-alpha/memory/a.md", "a")
        self.init()
        self.ok("vault.py", "backup")
        done = self.memory("revert", str(self.root / "-w-alpha/memory"), "HEAD")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertTrue((self.root / "-w-alpha/s.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
