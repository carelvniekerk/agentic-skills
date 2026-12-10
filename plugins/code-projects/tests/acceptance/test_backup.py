"""Acceptance tests for init, backup, the commit and push checks and the purge."""

# ruff: noqa: INP001, PT009

import json
import shutil
import unittest

from support import (
    BRANCH,
    MACHINE,
    OTHER_SECRET,
    SCRIPTS,
    SECRET,
    Case,
)

BIG = 101 * 1024 * 1024


class InitTest(Case):
    """AC-8 and AC-24."""

    def test_ac_8_refuses_while_a_nested_repository_exists(self) -> None:
        """A .git below the root stops init and is named."""
        self.write("-w-alpha/memory/MEMORY.md", "m\n")
        self.git(self.root / "-w-alpha/memory", "init", "-q")
        done = self.vault("init", str(self.remote), "--machine-id", MACHINE)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("-w-alpha/memory", done.stdout + done.stderr)
        self.assertFalse((self.root / ".git").exists())

    def test_ac_24_creates_the_machine_branch_and_pushes_nothing(self) -> None:
        """The branch is named after the machine and there is no main."""
        self.write("-w-alpha/s1.jsonl", "{}\n")
        self.init(review=False)
        ref = self.git(self.root, "symbolic-ref", "HEAD")
        self.assertEqual(ref, f"refs/heads/{BRANCH}")
        self.assertEqual(self.git(self.root, "branch", "--list", "main"), "")
        self.assertEqual(self.remote_refs(), [])


class ChecksTest(Case):
    """AC-9 to AC-13, AC-21 to AC-23."""

    def setUp(self) -> None:
        """Create one project."""
        super().setUp()
        self.write("-w-alpha/s1.jsonl", "{}\n")

    def commit(self, message: str = "c") -> int:
        """Stage everything and commit by hand, returning the exit code."""
        self.git(self.root, "add", "-A")
        return self.try_git("commit", "-qm", message).returncode

    def test_ac_9_pushes_nothing_before_a_review(self) -> None:
        """Neither backup nor a hand-made push reaches the remote."""
        # A global hooks path must not disable the repository's hooks.
        config = self.tmp / "gitconfig"
        config.write_text(f"[core]\n\thooksPath = {self.tmp / 'nohooks'}\n")
        self.env["GIT_CONFIG_GLOBAL"] = str(config)
        self.init(review=False)
        self.assertEqual(self.git(self.root, "remote"), "origin")
        done = self.vault("backup", "--push")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.commit(), 0)
        self.assertNotEqual(self.try_git("push", "origin", BRANCH).returncode, 0)
        self.assertEqual(self.remote_refs(), [])

    def test_ac_10_refuses_a_commit_with_a_secret(self) -> None:
        """The commit fails and the file is named."""
        self.init()
        self.write("-w-alpha/leak.txt", f"key = {SECRET}\n")
        self.git(self.root, "add", "-A")
        done = self.try_git("commit", "-qm", "leak")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("-w-alpha/leak.txt", done.stdout + done.stderr)
        self.assertNotIn(SECRET, done.stdout + done.stderr)
        self.assertEqual(self.head(), "")
        backup = self.vault("backup")
        self.assertEqual(backup.returncode, 1, backup.stdout + backup.stderr)
        self.assertEqual(self.head(), "")

    def test_ac_11_refuses_a_commit_with_an_oversize_file(self) -> None:
        """A file over 100 MiB cannot be committed."""
        self.init()
        with (self.root / "-w-alpha/big.bin").open("wb") as handle:
            handle.truncate(BIG)
        self.assertNotEqual(self.commit(), 0)
        self.assertEqual(self.head(), "")

    def test_ac_12_leaves_an_excluded_directory_out(self) -> None:
        """An excluded directory is not in the commit."""
        self.write("-w-secret/s2.jsonl", "{}\n")
        self.init(review=False)
        self.ok("vault.py", "exclude", "-w-secret")
        self.ok("vault.py", "backup")
        tracked = self.tracked()
        self.assertIn("-w-alpha/s1.jsonl", tracked)
        self.assertFalse([p for p in tracked if p.startswith("-w-secret")])

    def test_ac_13_pushes_only_the_machine_branch(self) -> None:
        """A matching push default and push --all add no other branch."""
        self.init()
        self.ok("vault.py", "backup", "--push")
        self.assertEqual(self.remote_refs(), [f"refs/heads/{BRANCH}"])
        self.git(self.root, "branch", "other")
        self.git(self.root, "config", "push.default", "matching")
        self.write("-w-alpha/s3.jsonl", "{}\n")
        self.ok("vault.py", "backup", "--push")
        self.try_git("push", "--all", "origin")
        self.assertEqual(self.remote_refs(), [f"refs/heads/{BRANCH}"])
        self.assertEqual(
            self.git(self.remote, "rev-parse", f"refs/heads/{BRANCH}"),
            self.head(),
        )

    def test_ac_21_refuses_a_push_holding_a_later_exclusion(self) -> None:
        """A commit made before the exclusion cannot be pushed unpurged."""
        self.write("-w-secret/s2.jsonl", "{}\n")
        self.init()
        self.ok("vault.py", "backup")
        self.ok("vault.py", "exclude", "-w-secret")
        self.assertNotEqual(self.try_git("push", "origin", BRANCH).returncode, 0)
        self.assertEqual(self.remote_refs(), [])

        # The older commit still holds it when the tip no longer does.
        self.git(self.root, "rm", "-r", "-q", "--cached", "--", "-w-secret")
        self.git(self.root, "commit", "-qm", "untrack", "--no-verify")
        self.assertNotIn("-w-secret/s2.jsonl", self.tracked())
        self.assertNotEqual(self.try_git("push", "origin", BRANCH).returncode, 0)
        self.assertEqual(self.remote_refs(), [])

    def test_ac_22_checks_survive_a_moved_plugin_and_fail_closed(self) -> None:
        """The hooks run a copy, and without the copy nothing gets through."""
        installed = self.tmp / "cache-v1" / "scripts"
        shutil.copytree(SCRIPTS, installed)
        done = self.run_script(
            "vault.py",
            "init",
            str(self.remote),
            "--machine-id",
            MACHINE,
            scripts=installed,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.ok("vault.py", "exclude")
        installed.parent.rename(self.tmp / "cache-v2")
        self.assertEqual(self.commit(), 0)
        self.git(self.root, "push", "-q", "origin", BRANCH)
        pushed = self.head()
        self.write("-w-alpha/leak.txt", SECRET)
        self.assertNotEqual(self.commit("leak"), 0)
        self.git(self.root, "rm", "-q", "--cached", "-f", "--", "-w-alpha/leak.txt")
        (self.root / "-w-alpha/leak.txt").unlink()
        shutil.rmtree(self.root / ".git" / "code-projects")
        self.write("-w-alpha/clean.txt", "clean\n")
        self.assertNotEqual(self.commit("clean"), 0)
        self.assertNotEqual(self.try_git("push", "origin", BRANCH).returncode, 0)
        self.assertEqual(
            self.git(self.remote, "rev-parse", f"refs/heads/{BRANCH}"),
            pushed,
        )

    def test_ac_23_accepts_one_match_and_not_a_changed_one(self) -> None:
        """Accepting a match covers that text only."""
        self.init()
        self.write("-w-alpha/leak.txt", f"{SECRET}\n")
        self.assertNotEqual(self.commit(), 0)
        listed = json.loads(self.ok("vault.py", "list"))
        matches = [m for p in listed["projects"] for m in p["secrets"]]
        self.assertEqual([m["path"] for m in matches], ["-w-alpha/leak.txt"])
        self.ok("vault.py", "accept", matches[0]["hash"])
        self.assertEqual(self.commit(), 0)
        self.write("-w-alpha/leak.txt", f"{OTHER_SECRET}\n")
        self.assertNotEqual(self.commit("changed"), 0)


class BackupTest(Case):
    """AC-25 and AC-26."""

    def setUp(self) -> None:
        """Back up one project."""
        super().setUp()
        self.write("-w-alpha/s1.jsonl", "{}\n")
        self.init()
        self.ok("vault.py", "backup")

    def test_ac_25_asks_before_including_a_new_directory(self) -> None:
        """A directory made after the review waits for a decision."""
        self.write("-w-gamma/s9.jsonl", "{}\n")
        before = self.head()
        done = self.vault("backup")
        self.assertEqual(done.returncode, 3, done.stdout + done.stderr)
        self.assertIn("-w-gamma", done.stdout)
        self.assertEqual(self.head(), before)
        self.write("-w-alpha/s2.jsonl", "{}\n")
        self.ok("vault.py", "backup", "--leave-new")
        self.assertIn("-w-alpha/s2.jsonl", self.tracked())
        self.assertNotIn("-w-gamma/s9.jsonl", self.tracked())

    def test_ac_26_skips_one_oversize_file_after_a_yes(self) -> None:
        """The large file is ignored and the rest is committed."""
        self.write("-w-alpha/s2.jsonl", "{}\n")
        with (self.root / "-w-alpha/big.bin").open("wb") as handle:
            handle.truncate(BIG)
        done = self.vault("backup")
        self.assertEqual(done.returncode, 3, done.stdout + done.stderr)
        self.assertIn("-w-alpha/big.bin", done.stdout)
        self.ok("vault.py", "backup", "--ignore-large")
        self.assertIn("-w-alpha/s2.jsonl", self.tracked())
        self.assertNotIn("-w-alpha/big.bin", self.tracked())
        self.assertIn("-w-alpha/big.bin", (self.root / ".gitignore").read_text())


class PurgeTest(Case):
    """AC-19 and AC-20."""

    def setUp(self) -> None:
        """Push two commits that hold the directory to be excluded."""
        super().setUp()
        self.write("-w-alpha/s1.jsonl", "{}\n")
        self.write("-w-secret/s2.jsonl", "one\n")
        self.init()
        self.ok("vault.py", "backup", "--push")
        self.write("-w-secret/s2.jsonl", "one\ntwo\n")
        self.ok("vault.py", "backup", "--push")
        self.live = self.write("-w-alpha/s1.jsonl", "{}\nlive\n")
        self.ok("vault.py", "exclude", "-w-secret")

    def holding(self, repo: object) -> str:
        """List the commits of any ref that touch the excluded directory."""
        return self.git(repo, "log", "--all", "--format=%H", "--", "-w-secret")

    def test_ac_19_removes_the_directory_from_both_histories(self) -> None:
        """No commit holds it and no working file changes."""
        self.ok("vault.py", "purge", "--yes")
        self.assertEqual(self.holding(self.root), "")
        self.assertEqual(self.holding(self.remote), "")
        self.assertEqual(
            self.git(self.remote, "rev-parse", f"refs/heads/{BRANCH}"),
            self.head(),
        )
        blobs = self.git(self.remote, "rev-list", "--objects", "--all")
        self.assertNotIn("-w-secret", blobs)
        self.assertEqual(self.live.read_text(), "{}\nlive\n")
        self.assertEqual((self.root / "-w-secret/s2.jsonl").read_text(), "one\ntwo\n")
        self.assertIn("-w-alpha/s1.jsonl", self.tracked())

    def test_ac_20_changes_nothing_without_a_yes(self) -> None:
        """Declining leaves the branch and the remote as they were."""
        local = self.head()
        remote = self.git(self.remote, "rev-parse", f"refs/heads/{BRANCH}")
        done = self.vault("purge")
        self.assertEqual(done.returncode, 3, done.stdout + done.stderr)
        self.assertIn("-w-secret", done.stdout)
        self.assertEqual(self.head(), local)
        self.assertEqual(
            self.git(self.remote, "rev-parse", f"refs/heads/{BRANCH}"),
            remote,
        )


if __name__ == "__main__":
    unittest.main()
