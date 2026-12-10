"""Acceptance tests for import-chat, retro, cleanup, consolidate and chat."""

# ruff: noqa: INP001, PT009

import json
import re
import unittest

from support import PLUGIN, SONNET, Case, record, usage


class ImportTest(Case):
    """AC-14 and AC-15."""

    def setUp(self) -> None:
        """Put one session on another machine's branch."""
        super().setUp()
        other = self.tmp / "other"
        self.git(self.tmp, "init", "-q", "-b", "mac/othermac", str(other))
        (other / "-w-beta").mkdir()
        (other / "-w-beta/s7.jsonl").write_text("from the other mac\n")
        self.git(other, "add", "-A")
        self.git(other, "commit", "-qm", "c")
        self.git(other, "push", "-q", str(self.remote), "mac/othermac")
        self.write("-w-alpha/s1.jsonl", "{}\n")
        self.init()
        self.ok("vault.py", "backup")

    def bring(self) -> int:
        """Import the session into the alpha project."""
        return self.run_script(
            "importer.py",
            "import",
            "othermac",
            "s7",
            "--into",
            "-w-alpha",
        ).returncode

    def test_ac_14_writes_the_session_and_nothing_else(self) -> None:
        """The branch and the other files stay as they were."""
        before = self.head()
        self.assertEqual(self.bring(), 0)
        written = self.root / "-w-alpha/s7.jsonl"
        self.assertEqual(written.read_text(), "from the other mac\n")
        self.assertEqual(self.head(), before)
        status = self.git(self.root, "status", "--porcelain", "-uall")
        self.assertEqual(status, "?? -w-alpha/s7.jsonl")

    def test_ac_15_does_not_overwrite_an_imported_session(self) -> None:
        """A second import is refused."""
        self.assertEqual(self.bring(), 0)
        self.write("-w-alpha/s7.jsonl", "continued here\n")
        self.assertEqual(self.bring(), 1)
        text = (self.root / "-w-alpha/s7.jsonl").read_text()
        self.assertEqual(text, "continued here\n")


class RetroTest(Case):
    """AC-16."""

    def due(self) -> list[str]:
        """List the sessions due under a cap of two."""
        out = self.ok("retro_state.py", "due", "--limit", "2")
        return [d["session"] for d in json.loads(out)["due"]]

    def test_ac_16_keeps_sessions_over_the_cap_due(self) -> None:
        """The second run takes the session the cap left over."""
        for session in ("s1", "s2", "s3", "same"):
            self.write(f"-w-alpha/{session}.jsonl", f"{session}\n")
        self.ok("retro_state.py", "record", "same")
        first = self.due()
        self.assertEqual(len(first), 2)
        self.ok("retro_state.py", "record", *first)
        second = self.due()
        self.assertEqual(sorted(first + second), ["s1", "s2", "s3"])
        self.ok("retro_state.py", "record", *second)
        self.assertEqual(self.due(), [])
        self.write("-w-alpha/s2.jsonl", "s2\nmore\n")
        self.assertEqual(self.due(), ["s2"])


class OrganiseTest(Case):
    """AC-27 and AC-28."""

    def test_ac_27_removes_only_what_was_ticked(self) -> None:
        """Without a yes nothing goes, and with it only the named directory."""
        (self.root / "-private-tmp-scratch").mkdir()
        (self.root / "-private-tmp-empty").mkdir()
        self.write("-w-alpha/s1.jsonl", "{}\n")
        proposed = json.loads(self.ok("organise.py", "junk"))
        names = [p["directory"] for p in proposed["junk"]]
        self.assertIn("-private-tmp-scratch", names)
        self.assertNotIn("-w-alpha", names)
        declined = self.run_script(
            "organise.py",
            "cleanup",
            "--delete",
            "-private-tmp-scratch",
        )
        self.assertEqual(declined.returncode, 3, declined.stderr)
        self.assertTrue((self.root / "-private-tmp-scratch").exists())
        self.ok("organise.py", "cleanup", "--delete", "-private-tmp-scratch", "--yes")
        self.assertFalse((self.root / "-private-tmp-scratch").exists())
        self.assertTrue((self.root / "-private-tmp-empty").exists())
        self.assertTrue((self.root / "-w-alpha/s1.jsonl").exists())

    def test_ac_28_shows_two_directories_of_one_remote_as_one(self) -> None:
        """The grouping is proposed, recorded and used, and no file moves."""
        for name, request in (("one", "a"), ("two", "b")):
            work = self.tmp / name
            self.git(self.tmp, "init", "-q", str(work))
            self.git(work, "remote", "add", "origin", "git@example.invalid:o/app.git")
            self.transcript(
                f"-w-{name}/{name}.jsonl",
                record(request, usage(1, 5), model=SONNET, cwd=str(work)),
            )
        groups = json.loads(self.ok("organise.py", "groups"))["groups"]
        self.assertEqual(sorted(groups[0]["directories"]), ["-w-one", "-w-two"])
        self.ok("organise.py", "group", "mine", "-w-one", "-w-two")
        projects = json.loads(self.ok("report.py", "--days", "30"))["projects"]
        self.assertEqual([p["name"] for p in projects], ["mine"])
        self.assertEqual(sorted(projects[0]["directories"]), ["-w-one", "-w-two"])
        self.assertEqual(projects[0]["tokens"]["output"], 10)
        self.assertTrue((self.root / "-w-one/one.jsonl").exists())
        self.assertTrue((self.root / "-w-two/two.jsonl").exists())


class ChatSkillTest(unittest.TestCase):
    """AC-32, as far as a test without a model can show it."""

    def test_ac_32_chat_may_only_run_the_report(self) -> None:
        """The skill grants the report command and no way to read transcripts."""
        text = (PLUGIN / "skills/chat/SKILL.md").read_text()
        front = text.split("---\n")[1]
        tools = re.search(r"^allowed-tools: (.+)$", front, re.MULTILINE)
        self.assertIsNotNone(tools)
        granted = re.findall(r"\w+(?:\([^)]*\))?", tools.group(1))
        self.assertTrue(granted)
        for tool in granted:
            self.assertRegex(tool, r"^Bash\(.*scripts/report\.py.*\)$")
        self.assertIn("scripts/report.py", text.split("---\n", 2)[2])


if __name__ == "__main__":
    unittest.main()
