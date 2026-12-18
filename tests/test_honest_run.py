"""Small synthetic control for the offline audit. No live model."""

import json
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from scripts import honest_run as h
from scripts.semantic_probe import Stop


class HonestTests(unittest.TestCase):
    def setUp(self):
        self.data = {'answers': [dict(source_id='first', participant_id='A', text='I read books.'),
                                 dict(source_id='second', participant_id='B', text='I read poetry.')],
                     'cases': [dict(case_id='test', finding='A said "I read poetry."',
                                    claimed_citations=[dict(participant_id='A', quote='I read poetry.')])]}
        self.audit = dict(schema='tonightly.pair.v1', mode='live', status='complete',
                          scored=False, manifest_sha256=h.pair.LOCK_SHA)

        def fake(prompt, info, system, seconds):
            info.update(request_attempted=True, cli_flags=['test'], models_reported=['mock'])
            if system == h.pair.SYSTEMS['direct']:
                return json.dumps({'test': dict(verdict='contradicted', citation='wrong_participant')})
            return '```json\n{"test":{"first":"context","second":"context"}}\n```'

        h.pair.generate(self.data, self.audit, fake)

    def test_preserves_original(self):
        before = deepcopy(self.audit)
        with patch.object(h.pair.cli, 'invoke') as call:
            h.inject(self.audit, self.data, 'test', 'second')
            call.assert_not_called()
        self.assertEqual(before, self.audit)

    def test_breaks_incomplete_and_edited(self):
        result = h.inject(self.audit, self.data, 'test', 'second')
        self.assertEqual(result['missing_relation'], 'rejected')
        self.assertEqual(result['edited_prediction'], 'rejected')

    def test_semantic_blind_spot(self):
        result = h.inject(self.audit, self.data, 'test', 'second')
        self.assertEqual(result['original'], 'insufficient_evidence')
        self.assertEqual(result['simulated_verdict'], 'supported')
        self.assertEqual(result['simulated_citation'], 'wrong_participant')

    def test_unexpected_source_stops(self):
        self.assertRaises(Stop, h.inject, self.audit, self.data, 'test', 'missing')

    def test_rejects_unrelated_capture(self):
        self.assertRaises(Stop, h.capture, 'unrelated', Path('p'), Path('s'), {})

    def test_markdown_bound_to_capture_and_replay(self):
        p, s = h.review_pair.paths(h.LOG)
        replay = h.review_pair.audit_pair(p, s)
        text = h.LOG.read_text(encoding='utf-8')
        raw = h.capture(text, p, s, replay)
        self.assertIn(s.name, raw)
        self.assertRaises(Stop, h.capture, text.replace('direct | verdict', 'direct | invented'),
                          p, s, replay)
