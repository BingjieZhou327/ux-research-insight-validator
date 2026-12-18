"""Coverage checks on the synthetic Tonightly development interviews."""

import json
import unittest

from citation_checker import build_index
from scripts.scope_probe import DATA, check_scope


REQUEST = "explicitly requested personalized event recommendations."
ALL = f"All participants {REQUEST}"
P01 = {"participant_id": "P01", "quote": "I want personalized event recommendations."}


class ScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = build_index(json.loads(DATA.read_text(encoding="utf-8")))

    def test_same_quote_different_scope(self):
        single = check_scope(self.index, f"P01 {REQUEST}", [P01])
        group = check_scope(self.index, ALL, [P01])
        self.assertEqual(single["citation_checks"], group["citation_checks"])
        self.assertEqual(group["citation_checks"][0]["result"]["status"], "exact_match")
        self.assertEqual(single["scope"], "rule_not_triggered")
        self.assertEqual(group["scope"], "review_missing_citations")
        self.assertEqual(group["without_verified_citation"], ["P02", "P03", "P04", "P05"])

    def test_every_participant_triggers_review(self):
        case = check_scope(self.index, f"Every participant {REQUEST}", [P01])
        self.assertEqual(case["scope"], "review_missing_citations")
        self.assertEqual(case["verified_speakers"], ["P01"])

    def test_non_universal_openings(self):
        for opening in ("Not all participants", "Not every participant", "Some participants"):
            with self.subTest(opening=opening):
                case = check_scope(self.index, f"{opening} {REQUEST}", [P01])
                self.assertEqual(case["scope"], "rule_not_triggered")

    def test_repetition_does_not_add_speakers(self):
        case = check_scope(self.index, ALL, [P01] * 5)
        self.assertEqual(case["verified_speakers"], ["P01"])
        self.assertEqual(case["scope"], "review_missing_citations")

    def test_invalid_citations_do_not_count(self):
        wrong_speaker = {"participant_id": "P02", "quote": P01["quote"]}
        fabricated = {"participant_id": "P03", "quote": "I always use recommendations."}
        case = check_scope(self.index, ALL, [wrong_speaker, fabricated])
        self.assertEqual(case["verified_speakers"], [])
        self.assertEqual(case["scope"], "review_missing_citations")

    def test_no_citations_requires_review(self):
        case = check_scope(self.index, ALL, [])
        self.assertEqual(case["scope"], "review_missing_citations")
        self.assertEqual(case["without_verified_citation"], case["participants"])

    def test_full_coverage_does_not_establish_agreement(self):
        # Including P03's preference for browsing still counts as citing P03.
        quotes = [
            {"participant_id": turn["participant_id"], "quote": turn["text"]}
            for turn in self.index.values()
        ]
        case = check_scope(self.index, ALL, quotes)
        self.assertEqual(case["without_verified_citation"], [])
        self.assertEqual(case["scope"], "all_cited_review_meaning")
        self.assertEqual(case["semantic_verdict"], "not_evaluated")

    def test_empty_index_is_rejected(self):
        with self.assertRaises(ValueError):
            check_scope({}, ALL, [])
