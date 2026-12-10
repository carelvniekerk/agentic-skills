"""A request copied into a second directory is counted once."""

# ruff: noqa: INP001, PT009

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "acceptance"))

from support import Case, record, usage


class AttributionTest(Case):
    """Copied transcripts must not inflate the totals."""

    def test_a_copied_request_goes_to_the_folder_it_ran_in(self) -> None:
        """The copy in another directory adds nothing."""
        line = record("a", usage(10, 5), cwd="/w/zeta")
        self.transcript("-w-alpha/copy.jsonl", line)
        self.transcript("-w-zeta/original.jsonl", line)
        report = json.loads(self.ok("report.py", "--days", "30"))
        output = {p["name"]: p["tokens"]["output"] for p in report["projects"]}
        self.assertEqual(output, {"zeta": 5})


if __name__ == "__main__":
    unittest.main()
