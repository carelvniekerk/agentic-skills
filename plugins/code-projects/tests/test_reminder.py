"""Tests for the weekly upkeep reminder hook."""

# ruff: noqa: INP001, PT009, S603

import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "hooks" / "upkeep-reminder.sh"
OLD = time.time() - 8 * 86400


class UpkeepReminderTest(unittest.TestCase):
    """The reminder speaks only when a week has passed, and once a week."""

    def setUp(self) -> None:
        """Create an empty projects root and cache."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "projects"
        self.cache = Path(tmp.name) / "cache"
        self.root.mkdir()
        self.cache.mkdir()

    def touch(self, path: Path, *, old: bool = False) -> None:
        """Create a file, optionally eight days old."""
        path.write_text("{}\n")
        if old:
            os.utime(path, (OLD, OLD))

    def run_hook(self) -> str:
        """Run the hook and return what it tells the user."""
        done = subprocess.run(
            [str(SCRIPT)],
            input='{"hook_event_name": "SessionStart"}',
            env={
                "PATH": os.environ["PATH"],
                "CODE_PROJECTS_ROOT": str(self.root),
                "CODE_PROJECTS_CACHE": str(self.cache),
            },
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)["systemMessage"] if done.stdout else ""

    def test_stale_backup_and_retro_are_both_named(self) -> None:
        """Both commands appear in one message."""
        (self.root / ".git").mkdir()
        self.touch(self.cache / "state.json", old=True)
        self.touch(self.root / "retro-state.json", old=True)
        message = self.run_hook()
        self.assertIn("/code-projects:backup", message)
        self.assertIn("/code-projects:retro", message)

    def test_only_the_stale_one_is_named(self) -> None:
        """A fresh backup is not mentioned."""
        (self.root / ".git").mkdir()
        self.touch(self.cache / "state.json")
        message = self.run_hook()
        self.assertNotIn("/code-projects:backup", message)
        self.assertIn("/code-projects:retro", message)

    def test_fresh_work_is_silent(self) -> None:
        """Nothing is due."""
        (self.root / ".git").mkdir()
        self.touch(self.cache / "state.json")
        self.touch(self.root / "retro-state.json")
        self.assertEqual(self.run_hook(), "")

    def test_it_reminds_once_a_week(self) -> None:
        """A second start is silent until the stamp is a week old."""
        (self.root / ".git").mkdir()
        self.assertNotEqual(self.run_hook(), "")
        self.assertEqual(self.run_hook(), "")
        os.utime(self.cache / "reminded", (OLD, OLD))
        self.assertNotEqual(self.run_hook(), "")

    def test_unused_plugin_is_silent(self) -> None:
        """No backup repository and no retro record means no reminder."""
        self.assertEqual(self.run_hook(), "")


if __name__ == "__main__":
    unittest.main()
