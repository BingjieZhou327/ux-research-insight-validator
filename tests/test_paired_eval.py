"""Offline contract and break tests on unrelated fictional text."""

import json
import unittest
from copy import deepcopy
from unittest.mock import patch

from scripts import paired_eval as pair, score_pair as scorer
from scripts.semantic_probe import Stop


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.t = dict(data_type='synthetic', questions={'q':'What do you read?'},
                      participants=[dict(participant_id='A', turns=[dict(question_id='q',
                          source_id='a', text='I like poetry.')]),
                                    dict(participant_id='B', turns=[dict(question_id='q',
                          source_id='b', text='I enjoy novels.')])])
        self.c = dict(cases=[dict(case_id='one', finding='A enjoys novels.', claimed_citations=[
            dict(participant_id='A', quote='I enjoy novels.')]),
            dict(case_id='two', finding='A likes poetry.', claimed_citations=[])])
        self.data = pair.payload(self.t, self.c)
        self.direct = {'one':dict(verdict='supported', citation='exact_match'),
                       'two':dict(verdict='supported', citation='not_applicable')}
        self.rels = {'one':{'a':'context', 'b':'context'}, 'two':{'a':'support', 'b':'context'}}
        self.audit = dict(schema='tonightly.pair.v1', mode='live', status='complete',
                          scored=False, manifest_sha256=pair.LOCK_SHA)
        self.calls = []
        pair.generate(self.data, self.audit, self.send)

    def send(self, prompt, info, *, system, seconds):
        self.calls.append(prompt)
        info.update(request_attempted=True, cli_flags=['mock'], models_reported=['mock'])
        return json.dumps(self.direct if system == pair.SYSTEMS['direct'] else self.rels)

    def test_identical_payload_and_no_history(self):
        self.assertEqual(self.calls, [pair.encode(self.data)] * 2)
        self.t['participants'][0]['turns'][0]['expected_verdict'] = 'private'
        self.c['cases'][0]['note'] = 'private'
        self.c['cases'][0]['claimed_citations'][0]['label'] = 'private'
        self.assertEqual(pair.payload(self.t, self.c), self.data)

    def test_preview_offline(self):
        audit = {}
        with patch.object(pair.cli, 'invoke') as send:
            pair.generate(self.data, audit, None)
            send.assert_not_called()
        self.assertTrue(all('predictions' not in a for a in audit['arms'].values()))

    def test_no_partial_score(self):
        del self.audit['arms']['validator']
        self.assertRaises(Stop, scorer.replay, self.audit, self.data)

    def test_last_answer_missing(self):
        del self.rels['two']['b']
        self.assertRaises(Stop, pair.response, json.dumps(self.rels), self.data, 'validator')

    def test_unknown_source(self):
        self.rels['two']['z'] = 'support'
        self.assertRaises(Stop, pair.response, json.dumps(self.rels), self.data, 'validator')

    def test_duplicate_source_key(self):
        bad = json.dumps(self.rels).replace('"a":', '"a":"counter","a":', 1)
        self.assertRaises(Stop, pair.response, bad, self.data, 'validator')

    def test_answer_omitted_from_direct(self):
        del self.direct['two']
        self.assertRaises(Stop, pair.response, json.dumps(self.direct), self.data, 'direct')

    def test_reject_free_text(self):
        self.direct['one']['explanation'] = 'PRIVATE_TEST_MARKER'
        audit = {}
        self.assertRaises(Stop, pair.generate, self.data, audit, self.send)
        self.assertNotIn('PRIVATE_TEST_MARKER', str(audit))

    def test_claim_and_quote_distinct(self):
        out, same = scorer.replay(self.audit, self.data)
        self.assertTrue(same)
        self.assertEqual(out['validator']['one']['verdict'], 'insufficient_evidence')
        self.assertEqual(out['validator']['one']['citation'], 'wrong_participant')

    def test_replay_detects_changed_prediction(self):
        self.audit['arms']['direct']['predictions']['one']['verdict'] = 'mixed'
        self.assertRaises(Stop, scorer.replay, self.audit, self.data)

    def test_replay_detects_changed_raw_text(self):
        self.audit['arms']['direct']['raw_model_text'] += ' '
        self.assertRaises(Stop, scorer.replay, self.audit, self.data)

    def test_model_drift_flag(self):
        self.audit['arms']['direct']['models_reported'] = ['other']
        self.assertFalse(scorer.replay(self.audit, self.data)[1])

    def test_denominators_gains_and_losses(self):
        refs = [dict(case_id='one', expected_verdict='insufficient_evidence',
                     expected_citation_status='wrong_participant'),
                dict(case_id='two', expected_verdict='supported',
                     expected_citation_status='not_applicable')]
        out, _ = scorer.replay(self.audit, self.data)
        out['validator']['two']['verdict'] = 'mixed'
        result = scorer.metrics(self.data['cases'], out, refs)
        self.assertEqual((result['quoted'], result['cases']), (1, 2))
        self.assertEqual(result['summary']['direct']['quote'], 0)
        self.assertEqual(result['summary']['validator']['quote'], 1)
        self.assertEqual(result['verdict_gains'], ['one'])
        self.assertEqual(result['verdict_losses'], ['two'])

    def test_invalid_flag_or_preview_blocked(self):
        for field, val in [('mode','preview'), ('status','stopped'), ('manifest_sha256','stale')]:
            copy = deepcopy(self.audit)
            copy[field] = val
            self.assertRaises(Stop, scorer.replay, copy, self.data)
