"""Design proposals and interview excerpts can change independently."""

import json
import unittest

from scripts.design_probe import DESIGNS, compare_designs, format_review
from scripts.pilot import load_pilot
from scripts.viewpoint_probe import EXAMPLES


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.data = load_pilot()
        self.examples = json.loads(EXAMPLES.read_text(encoding="utf-8"))
        self.plan = json.loads(DESIGNS.read_text(encoding="utf-8"))

    def review(self):
        return compare_designs(self.data, self.examples, self.plan)

    def test_quote_and_design_interventions_are_independent(self):
        rows = self.review()["comparisons"]
        actual = {
            (row["draft"], row["proposal"]): (row["missing_excerpts"], row["missing_features"])
            for row in rows
        }
        self.assertEqual(actual, {
            ("clipped", "A"): (["privacy_condition"], ["privacy_controls"]),
            ("clipped", "B"): (["privacy_condition"], []),
            ("restored", "A"): ([], ["privacy_controls"]),
            ("restored", "B"): ([], []),
        })

    def test_switching_features_changes_the_result_regardless_of_name(self):
        self.plan["proposals"] = {
            "C": {"manual_browsing": False, "privacy_controls": True, "budget_filter": False}
        }
        audit = self.review()
        for row in audit["comparisons"]:
            self.assertEqual(row["missing_features"], ["budget_filter", "manual_browsing"])
        text = "\n".join(format_review(audit))
        self.assertIn("D-P03-Q1", text)
        self.assertIn("D-P05-Q1", text)

    def test_unspecified_controls_need_clarification(self):
        del self.plan["proposals"]["A"]["privacy_controls"]
        self.plan["proposals"]["B"]["privacy_controls"] = None
        for row in self.review()["comparisons"]:
            self.assertEqual(row["unspecified_features"], ["privacy_controls"])
            self.assertEqual(row["missing_features"], [])

    def test_reject_string_booleans_and_numbers(self):
        for value in ("false", "true", 0, 1):
            with self.subTest(value=value):
                self.plan["proposals"]["A"]["privacy_controls"] = value
                with self.assertRaisesRegex(ValueError, "true, false or null"):
                    self.review()

    def test_reject_misspelled_feature(self):
        self.plan["proposals"]["A"]["privacy_control"] = True
        with self.assertRaisesRegex(ValueError, "unknown feature"):
            self.review()

    def test_stale_quote_stops_review(self):
        draft = next(item for item in self.examples["drafts"] if item["id"] == "clipped")
        draft["citations"][0]["quote"] = "I never said that."
        with self.assertRaisesRegex(ValueError, "quote_source_mismatch"):
            self.review()

    def test_reject_mismatched_question(self):
        self.plan["question_id"] = "other"
        with self.assertRaisesRegex(ValueError, "scope differ"):
            self.review()

    def test_reject_missing_viewpoint_rule(self):
        del self.plan["rules"]["privacy_condition"]
        with self.assertRaisesRegex(ValueError, "single-speaker topics"):
            self.review()

    def test_hypothesis_is_linked_to_the_full_transcript(self):
        audit = self.review()
        source = audit["topics"]["privacy_condition"]["sources"]["D-P04-Q1"]
        self.assertEqual(source["participant_id"], "P04")
        self.assertIn("if I could control my privacy settings", source["text"])
        self.assertEqual(audit["impact_status"], "hypothesis_only")
        self.assertTrue(audit["human_review_required"])
