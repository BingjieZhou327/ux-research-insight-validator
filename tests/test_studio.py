"""User-supplied, fictional examples independent of the event-booking fixtures."""
import base64
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZIP_DEFLATED

from scripts import insight as core, study_files as files, study_import as ingest

ROOT = Path(__file__).resolve().parents[1]/'data/development/library'


def doc(text, fmt='text', pid=''):
    return dict(text=text, format=fmt, speaker=pid)


def study(text, report, **options):
    return dict(dict(documents=[doc(text)], report=report, type='deidentified',
                     title='Independent study', method='rules', consent=False), **options)


def run(data):
    return core.analyze(ingest.prepare(data,{})['study'],'offline',{})


def file(raw, kind):
    return files.decode(dict(format=kind, bytes=base64.b64encode(raw).decode()))


class StudyTests(unittest.TestCase):
    def test_public_library_documents(self):
        data = study('', (ROOT/'report.md').read_text(encoding='utf8'),
                     documents=[doc((ROOT/'interviews.csv').read_text(encoding='utf8'),'csv')])
        with patch.object(ingest.cli, 'invoke',side_effect=AssertionError):
            audit=run(data)
        self.assertEqual((audit['checked'],audit['expected']), (25,25))
        self.assertEqual([r['verdict'] for r in audit['rows']],
            ['contradicted','insufficient_evidence','supported','insufficient_evidence','supported'])
        first, wrong, _, premium, correct = audit['rows']
        self.assertEqual(first['counter'],['LIB-02'])
        self.assertEqual(wrong['citation'],'wrong_participant')
        self.assertEqual(correct['citation'],'exact_match')
        self.assertEqual(wrong['support'],[])
        self.assertTrue(any(v['source_id']=='LIB-03' for v in premium['views']))
        self.assertEqual(audit['study']['answers'][0]['origin'],'Transcript 1 · CSV row 2')
        self.assertEqual(audit['study']['cases'][0]['origin'],'Report · line 3')

    def test_interviewer_context_time_and_wrap(self):
        data=study('[00:01] Moderator: What matters?\n**U12:** Sound\nquality.\n00:01:15 U20: Comfort.', 'Sound quality.')
        results=ingest.prepare(data,{})
        turns=results['study']['answers']
        self.assertIn('wrapped',results['notes'][0])
        self.assertEqual([t['participant_id'] for t in turns],['U12','U20'])
        self.assertEqual(turns[1]['question'],'What matters?')
        self.assertEqual(turns[0]['text'],'Sound\nquality.')

    def test_two_files_single_speaker(self):
        data=study('','U1 needs a ramp.',documents=[doc('I need a ramp.\nMore lighting.','text','U1'),
              doc('Q: How easy is it?\nParticipant: I use the stairs.','text','U2')])
        audit=run(data)
        self.assertEqual(audit['checked'],3)
        self.assertEqual(audit['rows'][0]['support'],['D1-L1'])
        self.assertEqual(audit['study']['answers'][-1]['participant_id'],'U2')

    def test_single_participant_continued(self):
        data=study('K2: I need a quiet room.', 'K2 needs a quiet room.')
        data['documents'].append(doc('K2:\nI do not need a quiet room.'))
        self.assertTrue(ingest.prepare(data,{})['notes'])
        row=run(data)['rows'][0]
        self.assertEqual((row['verdict'],row['counter']),('mixed',['D2-L1']))

    def test_extraction_preserves_headline_findings(self):
        data=study('K1: I want captions.', '# Findings\n## K1 wants captions\n1. Finding 2: K1 wants captions. K1 needs more time.')
        cases=ingest.prepare(data,{})['study']['cases']
        self.assertEqual([c['finding'] for c in cases], ['K1 wants captions','K1 wants captions.','K1 needs more time.'])

    def test_citation_not_entailment(self):
        data=study('S1: I want the price before I order.',
                   'S1 will pay for a subscription.\nEvidence: S1 “I want the price before I order.”')
        row=run(data)['rows'][0]
        self.assertEqual((row['citation'],row['verdict']),('exact_match','insufficient_evidence'))
        self.assertEqual(row['citations'][0]['matching_source_ids'],['D1-L1'])

    def test_similar_preference_different_wording(self):
        data=study('S1: I need the cost.\nS2: I want the total price.', 'S1 said, “I want the total price.”')
        proposal=ingest.prepare(data,{})['study']
        proposal['cases'][0]['claimed_citations'][0]['participant_id']='S2'
        row=core.analyze(proposal,'offline',{})['rows'][0]
        self.assertEqual((row['citation'],row['verdict']),('wrong_participant','insufficient_evidence'))

    def test_unattributed_and_shared_terms(self):
        data=study('C2: I use a pencil.\nC3: I draw on paper.', '“I use a pencil.”')
        result=ingest.prepare(data,{})
        self.assertTrue(result['notes'])
        row=run(data)['rows'][0]
        self.assertEqual(row['citation'],'unattributed')
        self.assertEqual(row['related'][0]['source_id'],'D1-L1')
        self.assertEqual(row['support'],[])

    def test_source_scope_and_long_condition(self):
        condition = 'I need a screen only if '+('the chart is large '*50)+'.'
        audit=run(study('A1: I need a screen.\nA2: '+condition,
                        'A1 needs a screen.\nAll participants need a screen.'))
        self.assertFalse(audit['rows'][0]['views'])
        cue=audit['rows'][1]['views'][0]
        self.assertEqual(cue['source_id'],'D1-L2')
        self.assertIsNone(cue['quote'])
        self.assertEqual(audit['study']['answers'][1]['text'],condition)

    def test_chinese_labels_and_counterexample(self):
        audit=run(study('问：哪一项最关键？\nP01：我需要字幕。\nP02：我不需要字幕。',
                        '# 主要发现\nP01需要字幕。P02说：“我需要字幕。”\n所有受访者都需要字幕。'))
        self.assertEqual(audit['checked'],6)
        self.assertEqual(audit['rows'][0]['verdict'],'supported')
        self.assertEqual(audit['rows'][1]['citation'],'wrong_participant')
        self.assertEqual(audit['rows'][2]['verdict'],'contradicted')

    def test_csv_multiline_and_escaped_quotes(self):
        rows,_=ingest.transcript(doc('speaker,response\nU1,"I said ""no"".\nI still disagree."','csv'),2)
        self.assertEqual(len(rows),1)
        self.assertIn('"no"',rows[0]['text'])

    def test_invalid_sources(self):
        for bad in [doc('No labels.'),doc('Q: Anything?'),doc('P01: Ok.\nQ: Anything else?'),
                    doc('id,answer\nP01,ok,extra','csv'), doc('PID,PID,text\nP1,P2,ok','csv'),
                    doc('participant,text\n','csv'),doc('S1: A\ns1: B'),doc('P01: xx\nP02:'),
                    doc('participant,text,source\nU1,good,A\nU2,good,a','csv')]:
            with self.subTest(bad=bad),self.assertRaises(core.Stop):
                run(study('','A finding.',documents=[bad]))

    def test_stops_on_partial_or_oversize(self):
        with self.assertRaises(core.Stop):
            run(study('P1: I like blue.','# Findings'))
        with self.assertRaises(core.Stop):
            run(study('P1: A.\n'*201,'Everything.'))
        with self.assertRaises(core.Stop):
            run(study('P1: A.\n'*51,'Everything.\n'*40))
        with self.assertRaises(core.Stop):
            run(study('P1: A.\n','Everything.\n'*41))

    def test_never_send_deidentified_or_unapproved_report(self):
        with patch.object(ingest.cli,'invoke',side_effect=AssertionError):
            for kind,consent in [('deidentified',True),('synthetic',False)]:
                with self.assertRaises(core.Stop):
                    run(study('R: I need a desk.', 'R needs a desk.', method='claude',type=kind,consent=consent))
            with self.assertRaises(core.Stop):
                core.analyze(ingest.prepare(study('R: I need a desk.', 'R needs a desk.'),{})['study'],'live',{})

    def test_model_extracts_only_verbatim_report_passages(self):
        a,b='R needs a desk.','R wants a window.'
        data=study('R: A transcript marker.',a+'\n'+b,type='synthetic',method='claude',consent=True)
        with patch.object(ingest.cli,'invoke',return_value=json.dumps([a,b])) as mocked:
            proposal=ingest.prepare(data,{})['study']
            self.assertEqual(json.loads(mocked.call_args.args[0]),dict(report=data['report']))
            self.assertEqual(proposal['cases'][1]['origin'],'Report · line 2')
            self.assertNotIn('report_text',core.payload(proposal))
            self.assertNotIn('origin',core.payload(proposal))
        for wrong in [[b,a],['Words never used.'],[],[a,a]]:
            with patch.object(ingest.cli,'invoke',return_value=json.dumps(wrong)),self.assertRaises(core.Stop):
                ingest.prepare(data,{})

    def test_contact_screen_before_extraction(self):
        address='sample'+'@'+'example.invalid'
        with patch.object(ingest.cli,'invoke',side_effect=AssertionError):
            for text,report in [('R: Fine.',address),('R: '+address,'R likes it.')]:
                with self.assertRaises(core.Stop):
                    run(study(text,report,type='synthetic',method='claude',consent=True))


class ReaderTests(unittest.TestCase):
    def test_text_files_and_rejection(self):
        for encoding in ('utf-8-sig','utf-16'):
            self.assertEqual(file('访谈\r\n原文'.encode(encoding),'txt')['text'],'访谈\n原文')
        for data,fmt in [(b'','md'),(b'\x00','txt'),(b'corrupt','docx'),(b'unknown','exe'),(b'bad','pdf')]:
            with self.assertRaises(core.Stop):
                file(data,fmt)

    def test_word_paragraph_and_runs(self):
        stream=io.BytesIO()
        with ZipFile(stream,'w',compression=ZIP_DEFLATED) as docx:
            docx.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>K2: </w:t><w:t>I love blue.</w:t></w:r></w:p><w:p><w:r><w:t>Second line.</w:t></w:r></w:p></w:body></w:document>')
        data=file(stream.getvalue(),'docx')
        self.assertEqual(data['text'],'K2: I love blue.\nSecond line.')
        self.assertIn('Word',data['notice'])

    @patch.object(files.shutil,'which',return_value='pdftotext')
    def test_pdf_blank_page_and_timeout(self,_):
        with patch.object(files.subprocess,'run') as call:
            call.return_value.stdout=b'One\fTwo\f'
            self.assertIn('Two',file(b'%PDF-bytes','pdf')['text'])
            self.assertEqual(call.call_args.kwargs['input'],b'%PDF-bytes')
            call.return_value.stdout=b'One\f \f'
            with self.assertRaises(core.Stop):
                file(b'%PDF-bytes','pdf')
            call.side_effect=subprocess.TimeoutExpired('reader',25)
            with self.assertRaises(core.Stop):
                file(b'%PDF-bytes','pdf')
