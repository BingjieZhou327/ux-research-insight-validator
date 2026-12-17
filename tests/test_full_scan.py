"""Coverage and failed-run regressions using synthetic development data only."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.full_scan import EXAMPLES, ScanError, review, scan


class FullScanTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLES.read_text(encoding="utf-8"))
        self.turns = [{"source_id": name, "text": "Fixture " + name} for name in "abc"]

    def test_last_answer_can_reverse_a_one_sided_reading(self):
        seen = []

        def relation(turn):
            key = turn["source_id"]
            seen.append(key)
            return {"a": "support", "b": "context", "c": "counter"}[key]

        result = scan(self.turns, "abc", relation)
        self.assertEqual(seen, ["a", "b", "c"])
        self.assertEqual(result["status"], "mixed")
        self.assertEqual(result["counter_ids"], ["c"])
        self.assertEqual(result["supporting_ids"], ["a"])

    def test_insufficient_only_when_all_answers_are_checked(self):
        result = scan(self.turns, "abc", lambda turn: "context")
        self.assertEqual(result["status"], "insufficient")
        self.assertEqual(result["expected_ids"], result["checked_ids"])

    def test_missing_duplicate_and_empty_inputs_stop(self):
        for rows in ([], self.turns[:2], self.turns[:2] + self.turns[:1],
                     self.turns + [{"source_id": "extra"}]):
            with self.subTest(rows=rows), self.assertRaises(ScanError):
                scan(rows, "abc", lambda turn: "context")
        with self.assertRaises(ScanError):
            scan([], [], lambda turn: "context")

    def test_failed_answer_cannot_become_a_verdict(self):
        visits = []

        def broken(turn):
            visits.append(turn["source_id"])
            if turn["source_id"] == "b":
                raise OSError("private test marker")
            return "support"

        with self.assertRaisesRegex(ScanError, "^answer 2 could not be processed$"):
            scan(self.turns, "abc", broken)
        self.assertEqual(visits, ["a", "b", "c"])

    def test_empty_text_and_unknown_relation_stop(self):
        with self.assertRaisesRegex(ScanError, "no valid relation"):
            scan(self.turns, "abc", lambda turn: "unreviewed")
        self.turns[-1]["text"] = " "
        with self.assertRaisesRegex(ScanError, "answer 3 unreadable"):
            scan(self.turns, "abc", lambda turn: "context")

    def test_same_citation_different_context(self):
        cases = review(self.data)["scenarios"]
        self.assertEqual([c["status"] for c in cases],
                         ["insufficient", "supported", "contradicted", "mixed"])
        for case in cases:
            self.assertEqual(case["citation"], cases[0]["citation"])
            self.assertTrue(case["citation_check"]["valid"])
            self.assertEqual(case["checked_ids"], case["expected_ids"])

    def test_stale_relation_and_wrong_quote_stop(self):
        self.data["scenarios"][0]["turns"][-1]["text"] = "Changed."
        with self.assertRaises(ScanError):
            review(self.data)
        self.data = json.loads(EXAMPLES.read_text(encoding="utf-8"))
        self.data["scenarios"][0]["citation"]["participant_id"] = "Other"
        with self.assertRaises(ScanError):
            review(self.data)

    def test_last_scenario_failure_leaves_no_partial_page(self):
        root = EXAMPLES.parents[2]
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            shutil.copy(root / "citation_checker.py", work)
            shutil.copytree(root / "scripts", work / "scripts",
                            ignore=shutil.ignore_patterns("__pycache__"))
            path = work / EXAMPLES.relative_to(root)
            path.parent.mkdir(parents=True)
            self.data["scenarios"][-1]["turns"].pop()
            path.write_text(json.dumps(self.data), encoding="utf-8")
            out = subprocess.run([sys.executable, "-m", "scripts.validate", "--full-scan"],
                                 cwd=work, capture_output=True, text=True)
            self.assertEqual(out.returncode, 1)
            self.assertIn("Scenario 4: answer 3 missing", out.stdout)
            self.assertIn(out.stdout.strip(), (work / "RUN_LOG.md").read_text())
            report, = list((work / "reports").glob("coverage-*.json"))
            audit = json.loads(report.read_text())
            self.assertEqual(audit["status"], "stopped")
            self.assertNotIn("scenarios", audit)
            self.assertFalse(report.with_suffix(".html").exists())
