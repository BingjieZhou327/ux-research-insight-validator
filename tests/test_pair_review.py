"""Regression tests for post-run analysis using only toy data."""

import tempfile
import unittest
from pathlib import Path

from scripts import review_pair as tool
from scripts.semantic_probe import Stop


class ReviewPairTests(unittest.TestCase):
    def setUp(self):
        self.cases = [dict(case_id=x, claimed_citations=[]) for x in ('a', 'b')]
        self.answers = {
            arm: {x:dict(verdict=v, citation='not_applicable') for x, v in zip(('a','b'), vals)}
            for arm, vals in [('direct', ['supported', 'supported']),
                              ('validator', ['insufficient_evidence', 'supported'])]}
        self.old = [dict(case_id=x, expected_verdict='supported',
                         expected_citation_status='not_applicable') for x in ('a','b')]
        self.new = [dict(self.old[0], expected_verdict='insufficient_evidence'), self.old[1]]

    def test_one_changed_label_can_reverse_the_order(self):
        views, changed = tool.compare(self.cases, self.answers, self.old, self.new)
        self.assertEqual(changed, ['a'])
        self.assertEqual(views['frozen_v2'], dict(direct=1, validator=2, total=2))
        self.assertEqual(views['original_draft'], dict(direct=2, validator=1, total=2))
        self.assertEqual(views['unchanged_verdicts'], dict(direct=1, validator=1, total=1))

    def test_no_verdict_change(self):
        views, changed = tool.compare(self.cases, self.answers, self.old, self.old)
        self.assertFalse(changed)
        self.assertEqual(views['frozen_v2'], views['unchanged_verdicts'])

    def test_changed_score_rejected(self):
        self.assertRaises(Stop, tool.check_saved, {'cases': 3}, {'cases': 2})

    def test_missing_alternative_label_rejected(self):
        self.assertRaises(Stop, tool.compare, self.cases, self.answers, self.old[:1], self.new)

    def test_ambiguous_capture_stops(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / 'capture.txt'
            p = 'pair-20261217T000000000000Z.json'
            s = 'score-20261217T000000000001Z.json'
            for name in [p, s]:
                (log.parent / name).touch()
            log.write_text(f'Audit: reports/{p}\nAudit: reports/{s}\n')
            self.assertEqual(tool.paths(log), [log.parent/p, log.parent/s])
            log.write_text(log.read_text() * 2)
            self.assertRaises(Stop, tool.paths, log)

    def test_html_escapes_supplied_text(self):
        item = dict(case_id='a', finding='<script>', original='supported', citation='not_applicable',
                    frozen='insufficient_evidence', rationale='A & B', sources=['s'],
                    direct=self.answers['direct']['a'], validator=self.answers['validator']['a'])
        page = tool.case_html(item, {'s':'<img>'}, True)
        self.assertIn('&lt;script&gt;', page)
        self.assertNotIn('<img>', page)
