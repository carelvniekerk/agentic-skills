"""Acceptance tests for dream's git steps.

Command-line contract: `memory_git.py snapshot MEMORY` prints JSON with `mode`
("git" or "copy") and `ref`. `memory_git.py commit MEMORY --message TEXT` records
the applied pass and prints JSON with `ref`, which `memory_git.py revert MEMORY
REF` undoes. In copy mode the ref of the snapshot is the one to revert to.
DREAMING_SNAPSHOTS holds the copies.
"""

# ruff: noqa: INP001, PT009, S603, S607

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "memory_git.py"


class MemoryGitTest(unittest.TestCase):
    """AC-17, AC-18 and AC-31."""

    def setUp(self) -> None:
        """Create a temporary HOME with one memory directory."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.root = self.tmp / "projects"
        self.memory = self.root / "-w-alpha" / "memory"
        self.memory.mkdir(parents=True)
        (self.memory / "MEMORY.md").write_text("before\n")
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.tmp),
            "DREAMING_SNAPSHOTS": str(self.tmp / "snapshots"),
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_NOSYSTEM": "1",
        }

    def git(self, cwd: Path, *args: str) -> str:
        """Run git and return its output."""
        env = self.env | {
            f"GIT_{who}_{what}": "t@example.invalid"
            for who in ("AUTHOR", "COMMITTER")
            for what in ("NAME", "EMAIL")
        }
        return subprocess.run(
            ["git", "-C", str(cwd), *args],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()

    def call(self, command: str, *args: str) -> dict:
        """Run memory_git.py, which must succeed."""
        done = subprocess.run(
            [sys.executable, str(SCRIPT), command, str(self.memory), *args],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return json.loads(done.stdout)

    def outer(self, ignore: str = "") -> Path:
        """Put the projects directory under git, with a transcript."""
        transcript = self.root / "-w-alpha" / "s1.jsonl"
        transcript.write_text("one\n")
        if ignore:
            (self.root / ".gitignore").write_text(ignore)
        self.git(self.root, "init", "-q")
        self.git(self.root, "add", "-A")
        self.git(self.root, "commit", "-qm", "base")
        return transcript

    def apply(self) -> str:
        """Snapshot, apply a change and return the ref that undoes it."""
        snapshot = self.call("snapshot")
        (self.memory / "MEMORY.md").write_text("after\n")
        applied = self.call("commit", "--message", "dream: apply consolidation")
        return snapshot["ref"] if snapshot["mode"] == "copy" else applied["ref"]

    def remote(self) -> Path:
        """Give the outer repository a bare remote that holds its branch."""
        bare = self.tmp / "remote.git"
        self.git(self.tmp, "init", "-q", "--bare", str(bare))
        self.git(self.root, "remote", "add", "origin", str(bare))
        self.git(self.root, "push", "-q", "origin", "HEAD")
        return bare

    def test_commit_pushes_dream_commits_to_the_remote(self) -> None:
        """The remote ends at the commit of the pass."""
        self.outer()
        bare = self.remote()
        self.call("snapshot")
        (self.memory / "MEMORY.md").write_text("after\n")
        applied = self.call("commit", "--message", "dream: apply consolidation")
        self.assertEqual(applied["push"], "pushed")
        self.assertEqual(self.git(bare, "rev-parse", "HEAD"), applied["ref"])

    def test_commit_does_not_publish_other_unpushed_commits(self) -> None:
        """A commit the user has not pushed keeps the branch local."""
        transcript = self.outer()
        bare = self.remote()
        before = self.git(bare, "rev-parse", "HEAD")
        transcript.write_text("two\n")
        self.git(self.root, "commit", "-qam", "chore: mine")
        self.call("snapshot")
        (self.memory / "MEMORY.md").write_text("after\n")
        applied = self.call("commit", "--message", "dream: apply consolidation")
        self.assertIn("other unpushed commits", applied["push"])
        self.assertEqual(self.git(bare, "rev-parse", "HEAD"), before)

    def test_commit_without_a_remote_says_so(self) -> None:
        """Nothing is pushed and the commit still happens."""
        self.outer()
        self.call("snapshot")
        (self.memory / "MEMORY.md").write_text("after\n")
        applied = self.call("commit", "--message", "dream: apply consolidation")
        self.assertEqual(applied["push"], "no remote")
        self.assertIsNotNone(applied["ref"])

    def test_ac_17_reverts_the_pass_and_nothing_else(self) -> None:
        """A later memory and a live transcript survive the revert."""
        transcript = self.outer()
        base = self.git(self.root, "rev-parse", "HEAD")
        transcript.write_text("one\nlive\n")
        ref = self.apply()
        (self.memory / "later.md").write_text("later\n")
        transcript.write_text("one\nlive\ntwo\n")
        self.call("revert", ref)
        self.assertEqual((self.memory / "MEMORY.md").read_text(), "before\n")
        self.assertEqual((self.memory / "later.md").read_text(), "later\n")
        self.assertEqual(transcript.read_text(), "one\nlive\ntwo\n")
        touched = self.git(
            self.root,
            "log",
            "--format=",
            "--name-only",
            f"{base}..HEAD",
        )
        self.assertEqual(
            set(touched.split()),
            {"-w-alpha/memory/MEMORY.md"},
            "only memory is committed",
        )

    def test_ac_18_restores_ignored_memory_from_a_copy(self) -> None:
        """Memory that git ignores is still revertible."""
        self.outer(ignore="/-w-alpha/\n")
        snapshot = self.call("snapshot")
        self.assertEqual(snapshot["mode"], "copy")
        self.assertTrue(snapshot["ref"].startswith(str(self.tmp / "snapshots")))
        (self.memory / "MEMORY.md").write_text("after\n")
        self.call("commit", "--message", "dream: apply consolidation")
        self.call("revert", snapshot["ref"])
        self.assertEqual((self.memory / "MEMORY.md").read_text(), "before\n")

    def test_ac_31_creates_a_repository_only_when_there_is_none(self) -> None:
        """No repository gives one in memory, an outer one is used."""
        self.call("snapshot")
        self.assertTrue((self.memory / ".git").is_dir())
        self.assertEqual(self.git(self.memory, "show", "HEAD:MEMORY.md"), "before")

    def test_ac_31_uses_an_outer_repository_without_nesting(self) -> None:
        """The snapshot lands in the repository git reports."""
        self.outer()
        (self.memory / "MEMORY.md").write_text("edited\n")
        self.call("snapshot")
        self.assertFalse((self.memory / ".git").exists())
        shown = self.git(self.root, "show", "HEAD:-w-alpha/memory/MEMORY.md")
        self.assertEqual(shown, "edited")


if __name__ == "__main__":
    unittest.main()
