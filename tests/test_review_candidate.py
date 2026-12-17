"""Test the administrative checks on miniature stand-ins."""

import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.check_review import BASE, assemble, check


class CandidateTests(unittest.TestCase):
    def setUp(self):
        def doc(**kwargs):
            return dict(dataset_id='toy', **kwargs)

        self.cases = doc(cases=[dict(case_id=i, claimed_citations=[]) for i in 'AB'])
        self.data = doc(data_type='synthetic', participants=[
            dict(participant_id='p', turns=[dict(source_id='s')])])
        self.draft = doc(labels=[dict(case_id=i, expected_verdict='supported',
                         expected_citation_status='not_applicable', expected_evidence=[],
                         additional_relevant_source_ids=[], expected_omitted_perspectives=[])
                                 for i in 'AB'])
        self.rev = doc(status='candidate', accepted_without_revision=['A'], proposals=[
            dict(case_id='B', changes=dict(expected_verdict='insufficient_evidence',
                 expected_citation_status='not_applicable'))])

    def build(self):
        return assemble(self.cases, self.data, self.draft, self.rev)

    def test_preserves_draft(self):
        result, counts = self.build()
        self.assertEqual('supported', self.draft['labels'][1]['expected_verdict'])
        self.assertEqual('insufficient_evidence', result[1]['expected_verdict'])
        self.assertEqual(counts['retained'] + counts['proposed'], counts['cases'])

    def test_missing_case(self):
        self.rev['accepted_without_revision'] = []
        self.assertRaises(ValueError, self.build)

    def test_double_decision(self):
        self.rev['accepted_without_revision'].append('B')
        self.assertRaises(ValueError, self.build)

    def test_unknown_source(self):
        self.rev['proposals'][0]['changes']['expected_evidence'] = [dict(source_id='bad')]
        self.assertRaises(ValueError, self.build)

    def test_unexpected_edit(self):
        self.rev['proposals'][0]['changes']['case_id'] = 'A'
        self.assertRaises(ValueError, self.build)

    def test_modified_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = shutil.copytree(BASE, Path(tmp) / 'candidate')
            with (base / 'reference/revisions.json').open('ab') as f:
                f.write(b' ')
            self.assertRaises(ValueError, check, base)

    def test_extra_file_in_input_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = shutil.copytree(BASE, Path(tmp) / 'candidate')
            (base / 'inputs/answers.json').write_text('{}')
            self.assertRaises(ValueError, check, base)
