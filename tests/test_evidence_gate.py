"""Check release guards with artificial values and no personal information."""

import unittest
from unittest.mock import patch

from scripts import evidence_gate as g


class GateTests(unittest.TestCase):
    def test_private_name(self):
        for path in ['data/private/raw.json', 'test/.env.local', 'dump.key', 'tonightly-review-12.json']:
            self.assertRaises(g.Stop, g.screen_name, path)

    def test_email(self):
        self.assertRaises(g.Stop, g.screen, b'reviewer' + b'@' + b'example.invalid')

    def test_secret_pattern(self):
        self.assertRaises(g.Stop, g.screen, b'sk-' + b'ant-' + b'A'*24)

    def test_normal_text(self):
        g.screen(b'P01 asked to see the full cost.')
        g.screen_name('reports/sensitivity-ABC.json')

    def test_rejects_binary(self):
        self.assertRaises(g.Stop, g.screen, b'no\x00text')

    def test_privacy_failure_blocks_replay(self):
        with patch.object(g.sys, 'argv', ['test']), patch.object(g, 'record_run') as log, \
                patch.object(g, 'screen_git', side_effect=g.Stop('blocked')), \
                patch.object(g, 'check_evidence') as evidence:
            self.assertEqual(g.run(), 1)
            evidence.assert_not_called()
            self.assertEqual(log.call_args.args[4]['consistency'], 'not_run')

    def test_inconsistent_replay_fails(self):
        with patch.object(g.sys, 'argv', ['test']), patch.object(g, 'record_run') as log, \
                patch.object(g, 'screen_git', return_value={}), \
                patch.object(g, 'check_evidence', side_effect=g.Stop('blocked')):
            self.assertEqual(g.run(), 1)
            self.assertEqual(log.call_args.args[4]['consistency'], 'failed')

    def test_success_never_signs(self):
        with patch.object(g.sys, 'argv', ['test']), patch.object(g, 'record_run') as log, \
                patch.object(g, 'screen_git', return_value={}), \
                patch.object(g, 'check_evidence', return_value=({}, [])):
            self.assertEqual(g.run(), 0)
            self.assertEqual(log.call_args.args[4]['human_signature'], 'not_checked')

    def test_statement_drift_blocks_release(self):
        v = {'frozen_v2':dict(direct=3,validator=4,total=4),
             'original_draft':dict(direct=4,validator=3,total=4),
             'unchanged_verdicts':dict(direct=3,validator=3,total=3)}
        obj = dict(views=v, quoted=4, summary={'direct':{'quote':4}, 'validator':{'quote':4}},
                   changed_verdicts=['T05'])
        text = ('| Frozen v2 | 3/4 | 4/4 | primary\n| Original draft | 4/4 | 3/4 | test\n'
                '| Cases with unchanged verdicts | 3/3 | 3/3 | test')
        g.check_table(text, obj)
        self.assertRaises(g.Stop, g.check_table, text.replace('3/4','4/4'), obj)

    def test_credential_is_never_echoed(self):
        marker = b'gh' + b'p_' + b'Z' * 32
        with self.assertRaises(g.Stop) as context:
            g.screen(marker)
        self.assertNotIn(marker.decode(), str(context.exception))

    def test_attribution_drift_with_unchanged_verdict_counts(self):
        row = dict(case_id='T05', original='contradicted', frozen='insufficient_evidence',
                   direct=dict(citation='wrong_participant', verdict='contradicted'),
                   validator=dict(citation='wrong_participant', verdict='insufficient_evidence'))
        g.check_disagreement([row])
        row['direct']['citation'] = 'exact_match'
        self.assertRaises(g.Stop, g.check_disagreement, [row])
