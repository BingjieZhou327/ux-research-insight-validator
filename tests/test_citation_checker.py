import json
import unittest
from pathlib import Path
from citation_checker import build_index, check_citation, check_generated_evidence


class CitationTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.data = json.loads((root / 'data/development/transcripts.json').read_text())
        self.index = build_index(self.data)
        self.quote = 'I want personalized event recommendations.'

    def test_exact(self):
        self.assertEqual(check_citation(self.index,'P01',self.quote)['status'],'exact_match')

    def test_wrong_participant(self):
        self.assertEqual(check_citation(self.index,'P02',self.quote)['status'],'wrong_participant')

    def test_not_found(self):
        self.assertEqual(check_citation(self.index,'P03','I love personalized recommendations.')['status'],'not_found')

    def test_whitespace(self):
        self.assertEqual(check_citation(self.index,'P01','“I want  personalized event recommendations.”')['status'],'exact_match')

    def test_empty(self):
        with self.assertRaises(ValueError):
            check_citation(self.index,'P01','  ')

    def test_generated_valid(self):
        self.assertTrue(check_generated_evidence(self.index,{'source_id':'D-P01-Q1','participant_id':'P01','quote':self.quote})['valid'])

    def test_generated_wrong_source(self):
        self.assertFalse(check_generated_evidence(self.index,{'source_id':'D-P03-Q1','participant_id':'P01','quote':self.quote})['valid'])

    def test_generated_wrong_quote(self):
        self.assertFalse(check_generated_evidence(self.index,{'source_id':'D-P03-Q1','participant_id':'P03','quote':self.quote})['valid'])

    def test_generated_unknown_source(self):
        self.assertFalse(check_generated_evidence(self.index,{'source_id':'unknown','participant_id':'P01','quote':self.quote})['valid'])

    def test_duplicate_source(self):
        self.data['participants'][1]['turns'][0]['source_id']='D-P01-Q1'
        with self.assertRaises(ValueError):
            build_index(self.data)


if __name__ == '__main__':
    unittest.main()
