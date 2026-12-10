"""The design's boundary checks and the shared report contract."""

# ruff: noqa: INP001, PT009

import json
import re
import unittest

from support import PLUGIN, SCRIPTS, Case, record, usage

DREAMING = PLUGIN.parent / "dreaming"
LOCAL = {
    "usage",
    "pricing",
    "projects",
    "secret_scan",
    "vault",
    "report",
    "importer",
    "organise",
    "retro_state",
}
ALLOWED = {
    "usage": set(),
    "pricing": set(),
    "projects": set(),
    "secret_scan": set(),
    "vault": {"secret_scan"},
    "report": {"usage", "pricing", "projects"},
    "importer": {"vault"},
    "organise": {"projects", "vault"},
    "retro_state": set(),
}
FORBIDDEN = re.compile(
    r"\bgit\b[^\n|`]*?\s(checkout|switch|pull|merge|rebase|clean|stash)\b"
    r"""|["'](checkout|switch|pull|merge|rebase|clean|stash)["']"""
    r"|reset\s+--hard|[\"']--hard[\"']",
)


class BoundaryTest(unittest.TestCase):
    """The module table of the design, checked on the source."""

    def source(self, name: str) -> str:
        """Read one script, which must exist."""
        return (SCRIPTS / f"{name}.py").read_text()

    def test_scripts_import_only_what_the_design_allows(self) -> None:
        """Dependencies point one way."""
        for name, allowed in ALLOWED.items():
            imports = re.findall(
                r"^\s*(?:from|import)\s+(\w+)",
                self.source(name),
                re.MULTILINE,
            )
            self.assertLessEqual(set(imports) & LOCAL, allowed, name)

    def test_only_vault_and_projects_start_git(self) -> None:
        """One module owns the writes and one reads remotes."""
        for name in set(ALLOWED) - {"vault", "projects"}:
            self.assertNotRegex(self.source(name), r"""["']git["']""", name)

    def test_no_forbidden_git_subcommand(self) -> None:
        """No script or skill moves the working tree."""
        files = [
            *SCRIPTS.glob("*.py"),
            *PLUGIN.glob("skills/*/SKILL.md"),
            *DREAMING.glob("scripts/*.py"),
            *DREAMING.glob("skills/*/SKILL.md"),
        ]
        self.assertTrue((SCRIPTS / "vault.py") in files)
        for path in files:
            for number, line in enumerate(path.read_text().splitlines(), 1):
                if not line.startswith("|"):
                    self.assertIsNone(FORBIDDEN.search(line), f"{path}:{number}")

    def test_pane_opens_only_from_commands_and_presses(self) -> None:
        """Every ui.open sits in a command.run hook or a press handler."""
        text = (PLUGIN / "hooks/register.tsx").read_text()
        calls = [m.start() for m in re.finditer(r"\$\.ui\.open\(", text)]
        self.assertTrue(calls)
        for call in calls:
            owners = re.findall(r"\bon\(\s*'([\w.]+)'|\b(onPress)\b", text[:call])
            self.assertIn(owners[-1], [("command.run", ""), ("", "onPress")])

    def test_mod_runs_only_the_report(self) -> None:
        """The mod reaches no other script."""
        text = "".join(
            p.read_text()
            for p in [PLUGIN / "hooks/register.tsx", *PLUGIN.glob("lib/*.ts")]
        )
        self.assertEqual(set(re.findall(r"scripts/(\w+)\.py", text)), {"report"})


class ContractTest(Case):
    """The one example of the report that both test suites read."""

    def fixture(self) -> dict:
        """Read the canonical fixture."""
        return json.loads((PLUGIN / "tests/acceptance/report-fixture.json").read_text())

    def test_the_mod_copy_matches_the_fixture(self) -> None:
        """The harness cannot import JSON, so the copy must not drift."""
        text = (PLUGIN / "tests/acceptance/report-fixture.ts").read_text()
        self.assertEqual(
            json.loads(text.removeprefix("export default ")),
            self.fixture(),
        )

    def test_the_report_has_the_fixtures_shape(self) -> None:
        """report.py writes the same keys at every level and caches them."""
        use = usage(5, 5)
        self.transcript("-w-alpha/s1.jsonl", record("a", use))
        out = self.ok("report.py", "--days", "30")
        report = json.loads(out)
        want = self.fixture()
        self.assertEqual(set(report), set(want))
        got, example = report["projects"][0], want["projects"][0]
        self.assertEqual(set(got), set(example))
        self.assertEqual(set(got["tokens"]), set(example["tokens"]))
        for key in ("models", "days", "sessions"):
            self.assertEqual(set(got[key][0]), set(example[key][0]), key)
        cached = json.loads((self.cache / "report.json").read_text())
        self.assertEqual(cached, report)


if __name__ == "__main__":
    unittest.main()
