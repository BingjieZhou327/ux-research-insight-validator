"""End-to-end checks for the offline pilot review."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.pilot import ROOT


class IntegratedReviewTests(unittest.TestCase):
    def setUp(self):
        project = tempfile.TemporaryDirectory()
        self.addCleanup(project.cleanup)
        self.root = Path(project.name)
        shutil.copy(ROOT / "citation_checker.py", self.root)
        shutil.copytree(ROOT / "scripts", self.root / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        self.inputs = self.root / "data" / "development"
        shutil.copytree(ROOT / "data" / "development", self.inputs)

    def invoke(self, success=True):
        result = subprocess.run(
            [sys.executable, "-m", "scripts.validate"],
            cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout + result.stderr)
        self.assertIn(result.stdout.strip(), (self.root / "RUN_LOG.md").read_text())
        relative = result.stdout.split("Audit: ")[-1].strip()
        report = self.root / relative
        self.assertEqual(report.with_suffix(".html").exists(), success)
        return report

    def test_all_modules_share_evidence(self):
        report = self.invoke()
        audit = json.loads(report.read_text())
        self.assertEqual(audit["drafts"]["universal"]["scope"], "review_missing_citations")
        clipped = audit["drafts"]["clipped"]
        self.assertEqual(clipped["verified_speakers"], clipped["participants"])
        self.assertTrue(all(c["result"]["status"] == "exact_match" for c in clipped["citation_checks"]))
        self.assertEqual([v["participant_id"] for v in clipped["views"] if not v["excerpt_found"]], ["P04"])
        rows = {(row["draft"], row["proposal"]): row for row in audit["comparisons"]}
        self.assertEqual(len(rows), len(audit["drafts"]) * len(audit["proposals"]))
        self.assertEqual(rows["restored", "A"]["missing_features"], ["privacy_controls"])
        self.assertEqual(rows["clipped", "B"]["missing_excerpts"], ["privacy_condition"])
        self.assertEqual(audit["status"], "human_review_required")
        self.assertEqual(clipped["semantic_verdict"], "not_evaluated")

    def test_page_and_audit_match_and_repeat_runs_survive(self):
        first = self.invoke()
        second = self.invoke()
        self.assertNotEqual(first, second)
        for report in (first, second):
            page = report.with_suffix(".html").read_text()
            embedded = page.split('id="audit" type="application/json">')[1].split("</script>")[0]
            audit = json.loads(report.read_text())
            self.assertEqual(audit, json.loads(embedded))
            self.assertIn(report.name, page)
            for name, digest in audit["sha256"].items():
                self.assertEqual(hashlib.sha256((self.root / name).read_bytes()).hexdigest(), digest)

    def test_false_attribution_stops_before_rendering(self):
        path = self.inputs / "viewpoints.json"
        inputs = json.loads(path.read_text())
        inputs["drafts"][0]["citations"][0]["participant_id"] = "P04"
        path.write_text(json.dumps(inputs))
        audit = json.loads(self.invoke(success=False).read_text())
        self.assertEqual(audit["status"], "stopped")
        self.assertNotIn("comparisons", audit)

    def test_missing_input_is_recorded(self):
        for name in ("data/development/designs.json", "scripts/review.html"):
            with self.subTest(name=name):
                target = self.root / name
                saved = target.read_bytes()
                target.unlink()
                audit = json.loads(self.invoke(success=False).read_text())
                self.assertIn(name, audit["missing_files"])
                target.write_bytes(saved)

    def test_private_input_is_rejected_without_echoing_text(self):
        path = self.inputs / "transcripts.json"
        path.write_text(json.dumps({"data_type": "private", "text": "PRIVATE_TEST_MARKER"}))
        audit = self.invoke(success=False)
        self.assertNotIn("PRIVATE_TEST_MARKER", audit.read_text())
        self.assertNotIn("PRIVATE_TEST_MARKER", (self.root / "RUN_LOG.md").read_text())

    def test_quotes_cannot_close_embedded_data(self):
        path = self.inputs / "viewpoints.json"
        inputs = json.loads(path.read_text())
        marker = "Example </script> from an interview."
        inputs["drafts"][0]["summary"] = marker
        path.write_text(json.dumps(inputs))
        report = self.invoke()
        self.assertNotIn(marker, report.with_suffix(".html").read_text())
        self.assertIn(marker, report.read_text())
