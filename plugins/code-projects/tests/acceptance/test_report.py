"""Acceptance tests for reading transcripts and building the report."""

# ruff: noqa: INP001, PT009

import json
import unittest

from support import OPUS, SONNET, Case, record, usage


class ReportTest(Case):
    """AC-1 to AC-4."""

    def report(self) -> dict:
        """Build the 30-day report."""
        return json.loads(self.ok("report.py", "--days", "30"))

    def models(self, project: dict) -> dict:
        """Index a project's models by name."""
        return {m["model"]: m for m in project["models"]}

    def test_ac_1_counts_a_request_once_with_the_larger_output(self) -> None:
        """Two lines of one request are one request."""
        self.transcript(
            "-w-alpha/s1.jsonl",
            record("a", usage(10, 5)),
            record("a", usage(10, 40)),
            record("a", usage(10, 7)),
        )
        tokens = self.report()["projects"][0]["tokens"]
        self.assertEqual((tokens["input"], tokens["output"]), (10, 40))

    def test_ac_2_counts_advisor_tokens_under_the_advisor_model(self) -> None:
        """An advisor iteration is billed to its own model."""
        advisor = {"type": "advisor_message", "model": OPUS, **usage(300, 20)}
        use = usage(10, 5, iterations=[{"type": "message", **usage(10, 5)}, advisor])
        self.transcript("-w-alpha/s1.jsonl", record("a", use))
        project = self.report()["projects"][0]
        models = self.models(project)
        self.assertEqual(models[OPUS]["tokens"]["input"], 300)
        self.assertEqual(models[OPUS]["tokens"]["output"], 20)
        self.assertEqual(models[SONNET]["tokens"]["input"], 10)
        self.assertGreater(project["advisor_cost_usd"], 0)

    def test_ac_3_leaves_an_unknown_model_unpriced(self) -> None:
        """A model without a price has no cost and is listed."""
        self.transcript(
            "-w-alpha/s1.jsonl",
            record("a", usage(1000, 1000)),
            record("b", usage(1000, 1000), model="claude-unknown-9"),
        )
        report = self.report()
        models = self.models(report["projects"][0])
        self.assertIsNone(models["claude-unknown-9"]["cost_usd"])
        self.assertIn("claude-unknown-9", report["unpriced_models"])
        self.assertGreater(models[SONNET]["cost_usd"], 0)

    def test_ac_4_counts_only_requests_inside_the_window(self) -> None:
        """A request older than the window is left out."""
        self.transcript(
            "-w-alpha/s1.jsonl",
            record("new", usage(1, 11), age=29),
            record("old", usage(1, 99), age=31),
        )
        self.assertEqual(self.report()["projects"][0]["tokens"]["output"], 11)


if __name__ == "__main__":
    unittest.main()
