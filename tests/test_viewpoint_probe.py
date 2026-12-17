"""Check quote coverage and the limits of the development topic codes."""

import json
import unittest

from scripts.pilot import load_pilot
from scripts.viewpoint_probe import EXAMPLES, group_views, review_citations, run_pilot


class ViewpointTests(unittest.TestCase):
    def setUp(self):
        self.data = load_pilot()
        self.examples = json.loads(EXAMPLES.read_text(encoding="utf-8"))

    def cases(self):
        audit = run_pilot(self.data, self.examples)
        return {case["id"]: case for case in audit["cases"]}

    def test_selective_draft_leaves_three_views_uncited(self):
        case = self.cases()["selective"]
        self.assertEqual(case["cited_participants"], ["P01", "P02"])
        checks = case["single_speaker_checks"]
        self.assertEqual({row["participant_id"] for row in checks}, {"P03", "P04", "P05"})
        self.assertFalse(any(row["speaker_cited"] for row in checks))

    def test_citing_every_speaker_can_still_omit_a_condition(self):
        case = self.cases()["clipped"]
        self.assertEqual(case["cited_participants"], case["participants"])
        missing = [row for row in case["single_speaker_checks"] if not row["excerpt_found"]]
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0]["topic"], "privacy_condition")
        self.assertEqual(missing[0]["source_ids"], ["D-P04-Q1"])
        self.assertTrue(missing[0]["speaker_cited"])

    def test_restoring_the_condition_links_all_three_excerpts(self):
        case = self.cases()["restored"]
        self.assertEqual(len(case["single_speaker_checks"]), 3)
        self.assertTrue(all(row["excerpt_found"] for row in case["single_speaker_checks"]))

    def test_reversed_summary_does_not_receive_a_semantic_verdict(self):
        self.examples["drafts"][-1]["summary"] = "Nobody cared about privacy."
        case = self.cases()["restored"]
        self.assertEqual(case["semantic_verdict"], "not_evaluated")

    def test_duplicate_codes_and_quotes_do_not_add_people(self):
        self.examples["anchors"].append(self.examples["anchors"][-1])
        citations = self.examples["drafts"][0]["citations"]
        citations.append(citations[0])
        case = self.cases()["selective"]
        self.assertEqual(len(case["single_speaker_checks"]), 3)
        self.assertEqual(case["cited_participants"], ["P01", "P02"])

    def test_same_words_from_another_source_do_not_fill_the_gap(self):
        index = {
            "x": {"participant_id": "A", "text": "I need control."},
            "y": {"participant_id": "B", "text": "I need control."},
        }
        first = {"participant_id": "A", "source_id": "x", "quote": "I need control."}
        second = {"participant_id": "B", "source_id": "y", "quote": "I need control."}
        groups = group_views(index, [dict(first, topic="alpha"), dict(second, topic="beta")])
        result = review_citations(index, groups, [second])
        linked = {row["topic"]: row["excerpt_found"] for row in result["single_speaker_checks"]}
        self.assertEqual(linked, {"alpha": False, "beta": True})

    def test_no_single_speaker_themes_returns_no_checks(self):
        for anchor in self.examples["anchors"]:
            anchor["topic"] = "shared"
        self.assertEqual(self.cases()["restored"]["single_speaker_checks"], [])

    def test_reject_unsupported_or_stale_anchor(self):
        self.examples["anchors"][0]["quote"] = "These words never appeared."
        with self.assertRaisesRegex(ValueError, "quote_source_mismatch"):
            self.cases()

    def test_reject_wrong_speaker(self):
        self.examples["drafts"][0]["citations"][0]["participant_id"] = "P02"
        with self.assertRaisesRegex(ValueError, "participant_source_mismatch"):
            self.cases()

    def test_incomplete_coding_stops_the_count(self):
        self.examples["anchors"].pop()
        with self.assertRaisesRegex(ValueError, "Incomplete coding"):
            self.cases()

    def test_an_unrelated_question_cannot_change_the_denominator(self):
        self.data["participants"][0]["turns"].append({
            "source_id": "extra", "question_id": "Q2", "text": "I prefer browsing events myself."
        })
        self.assertEqual(len(self.cases()["clipped"]["single_speaker_checks"]), 3)
