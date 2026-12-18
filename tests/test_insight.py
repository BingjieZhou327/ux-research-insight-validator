"""Regression, integration and fault tests. No account or network service required."""
import contextlib
import io
import json
import tempfile
import threading
import unittest
from copy import deepcopy
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch
from scripts import insight as core, insight_rules as rules, insight_eval as score, insight_app as app


def make():
    return core.clean(dict(data_type='synthetic',title='Museum audio guide',
        answers=[dict(participant_id='R1',source_id='S1',text='I would use audio guides only if I could use them offline.'),
                 dict(participant_id='R2',source_id='S2',text='I prefer a printed guide.'),
                 dict(participant_id='R1',source_id='S3',text='I want the captions on.')],
        cases=[dict(case_id='K',finding='R1 would use audio guides.',
                    claimed_citations=[dict(participant_id='R1',quote='I would use audio guides')])],
        design={'offline':'missing'}))


def reply(data):
    return {c['case_id']:dict(verdict='insufficient_evidence', citation='not_applicable',omissions=[],
                         relations={a['source_id']:'context' for a in data['answers']},
                         edit='Check the entire interview.') for c in data['cases']}


class InputTests(unittest.TestCase):
    def test_duplicate_keys(self):
        self.assertRaises(core.Stop,core.parse,'{"source":1,"source":2}')

    def test_rejects_reference_fields(self):
        d=make()
        d['cases'][0]['expected_verdict']='supported'
        self.assertRaises(core.Stop,core.clean,d)

    def test_duplicates(self):
        for k in ('answers','cases'):
            d=make()
            d[k].append(d[k][0])
            self.assertRaises(core.Stop,core.clean,d)

    def test_private_marker(self):
        d=make()
        d['data_type']='private'
        with patch.object(core.cli,'invoke') as send:
            self.assertRaises(core.Stop,core.analyze,d,'live',{})
            send.assert_not_called()

    def test_rejected_contact_not_printed(self):
        d=make()
        d['answers'][0]['text']='made'+'@'+'example.invalid'
        with self.assertRaises(core.Stop) as e:
            core.clean(d)
        self.assertNotIn('made',str(e.exception))

    def test_bad_claimed_person(self):
        d=make()
        d['cases'][0]['claimed_citations'][0]['participant_id']='MISSING'
        self.assertRaises(core.Stop,core.clean,d)

    def test_invalid_design(self):
        d=make()
        d['design']['privacy']='yes'
        self.assertRaises(core.Stop,core.clean,d)

    def test_script_text_is_data(self):
        d=make()
        marker='</script><script>bad()</script>'
        d['answers'][0]['text']=marker
        html=core.html(core.analyze(d,'offline',{}))
        self.assertNotIn(marker,html)
        self.assertNotIn('@@AUDIT@@',html)
        self.assertIn(r'\u003c/script',html)

    def test_no_model_for_offline(self):
        with patch.object(core.cli,'invoke') as send:
            row=core.analyze(make(),'offline',{})
            self.assertEqual(3,row['checked'])
            send.assert_not_called()


class RulesTests(unittest.TestCase):
    def test_conditions_outside_quote(self):
        r=core.results(make())[0]
        self.assertEqual(r['citation'],'exact_match')
        self.assertEqual(r['verdict'],'insufficient_evidence')
        self.assertEqual(r['citations'][0]['omitted_condition_ids'],['S1'])
        self.assertEqual(r['views'][0]['feature'],'missing')

    def test_included_feature_does_not_rewrite_evidence(self):
        d=make()
        before=core.results(d)[0]
        d['design']['offline']='included'
        after=core.results(d)[0]
        self.assertEqual(before['relations'],after['relations'])
        self.assertEqual('included',after['views'][0]['feature'])

    def test_wrong_source(self):
        d=make()
        d['cases'][0]['claimed_citations'][0]['source_id']='S3'
        row=core.results(d)[0]
        self.assertEqual(row['citation'],'wrong_source')
        self.assertEqual(row['cited'],[])

    def test_wrong_attribution_ignores_false_positive(self):
        d=make()
        c=d['cases'][0]
        c.update(finding='R1 said, "I prefer a printed guide."',
                 claimed_citations=[dict(participant_id='R1',quote='I prefer a printed guide.')])
        model=reply(d)
        model['K']['relations']['S2']='support'
        model['K']['verdict']='supported'
        r=core.results(d,model)[0]
        self.assertEqual((r['citation'],r['verdict'],r['support']),('wrong_participant','insufficient_evidence',[]))

    def test_late_answer_matters(self):
        d=make()
        d['cases'][0].update(finding='R1 said, "I want the captions on."',claimed_citations=[])
        r=core.results(d)[0]
        self.assertEqual(r['support'],['S3'])
        self.assertEqual(r['verdict'],'supported')

    def test_true_quote_does_not_prove_subscription(self):
        r=core.results(core.benchmark())[-1]
        self.assertEqual((r['citation'],r['verdict']),('exact_match','insufficient_evidence'))

    def test_scope_distinct_people(self):
        d=make()
        d['cases'][0]['finding']='Every participant needs audio guides.'
        obj=reply(d)
        obj['K']['relations'].update(S1='support',S3='support')
        r=core.results(d,obj)[0]
        self.assertEqual(r['threshold'],2)
        self.assertEqual(r['verdict'],'insufficient_evidence')

    def test_no_false_opposition_to_recommendations(self):
        findings=core.results(core.read(core.EXAMPLE))
        self.assertEqual(findings[0]['counter'],['D-P03-Q1'])

    def test_explicit_timing_conflict(self):
        self.assertTrue(rules.opposing_terms('i want alerts every day.', 'i only want weekend alerts.'))
        self.assertFalse(rules.opposing_terms('i want alerts every day.', 'i like alerts.'))

    def test_literal_keeps_conditions(self):
        self.assertTrue(rules.literal_turn('R1 would join only if they can leave.', 'I would join only if I can leave.', 'R1'))
        self.assertFalse(rules.literal_turn('R1 would join.', 'I would join only if I can leave.', 'R1'))

    def test_mixed_preserved(self):
        d=make()
        m=reply(d)
        m['K']['relations'].update(S1='support',S3='counter')
        self.assertEqual(core.results(d,m)[0]['verdict'],'mixed')

    def test_subject_pluralization_and_negation(self):
        data=make()
        data['cases'][0].update(finding='R1 wants the captions on.',claimed_citations=[])
        self.assertEqual(core.results(data)[0]['support'],['S3'])
        data['answers'][2]['text']='I do not want the captions on.'
        self.assertEqual(core.results(data)[0]['counter'],['S3'])
        data['answers'][2]['text']='I want the captions on only if I am traveling.'
        self.assertEqual(core.results(data)[0]['verdict'],'insufficient_evidence')

    def test_clipped_negation_is_visible(self):
        data=make()
        data['cases'][0].update(finding='R1 wants the captions on.',
            claimed_citations=[dict(participant_id='R1',quote='want the captions on.')])
        data['answers'][2]['text']='I do not want the captions on.'
        row=core.results(data)[0]
        self.assertEqual(row['citations'][0]['check_negation_ids'],['S3'])
        self.assertEqual((row['citation'],row['verdict']),('exact_match','contradicted'))

    def test_claimed_group_size_has_to_match(self):
        d=make()
        for t in d['answers']:
            t['text']='I want audio guides.'
        d['cases'][0].update(finding='All five participants want audio guides.',claimed_citations=[])
        self.assertEqual(core.results(d)[0]['verdict'],'insufficient_evidence')
        d['cases'][0]['finding']='All two participants want audio guides.'
        self.assertEqual(core.results(d)[0]['verdict'],'supported')

    def test_other_participant_not_allowed(self):
        d=make()
        m=reply(d)
        m['K']['relations']['S2']='support'
        self.assertEqual(core.results(d,m)[0]['support'],[])

    def test_named_majority_with_dissent(self):
        d=make()
        for t,pid in zip(d['answers'],('A1','B1','C1')):
            t.update(participant_id=pid,text='I want event reminders.')
        d['answers'][-1]['text']='I do not want event reminders.'
        d['cases']=[dict(case_id='m',finding='Most participants want event reminders.',claimed_citations=[])]
        m=core.results(d)[0]
        self.assertEqual((m['verdict'],m['counter']),('supported',['S3']))
        d['cases'][0]['finding']='All participants want event reminders.'
        self.assertEqual(core.results(d)[0]['verdict'],'contradicted')

    def test_all_same_content_distinct_speakers(self):
        d=make()
        for t in d['answers']:
            t['text']='I want to browse on my own.'
        d['cases']=[dict(case_id='u',finding='Every participant wants to browse on their own.',claimed_citations=[])]
        row=core.results(d)[0]
        self.assertEqual((row['verdict'],row['threshold']),('supported',2))

    def test_break_probe(self):
        probe=score.break_attempt(core.benchmark())
        self.assertTrue(probe['simulation_only'])
        self.assertEqual((probe['legacy'],probe['rechecked']),('supported','insufficient_evidence'))

    def test_new_context_omission(self):
        d=make()
        d['answers'][0].update(question='What do you need before attending?',
                               text='I need captions before deciding to attend.')
        d['cases'][0].update(finding='The only priorities for attending are price and quality.',claimed_citations=[])
        row=core.results(d)[0]
        self.assertEqual(row['views'][0]['topic'],'language')
        self.assertEqual(row['views'][0]['source_id'],'S1')
        self.assertEqual(row['views'][0]['feature'],'unknown')

    def test_omissions_disappear_with_changed_inputs(self):
        d=core.benchmark()
        first=core.results(d)[10]
        self.assertEqual(set(v['topic'] for v in first['views']),{'access','schedule','transit'})
        for t in d['answers']:
            if t['source_id'] in first['counter']:
                t['text']='I need to know the price.'
        self.assertEqual(core.results(d)[10]['views'],[])


class ModelTests(unittest.TestCase):
    def test_missing_or_invalid_labels(self):
        d=make()
        for change in ({'S1':'context'},dict(S1='context',S2='context',S3='unsure')):
            m=reply(d)
            m['K']['relations']=change
            self.assertRaises(core.Stop,core.structured,json.dumps(m),d)

    def test_missing_case_and_duplicate(self):
        self.assertRaises(core.Stop,core.structured,'{}',make())
        self.assertRaises(core.Stop,core.structured,'{"K":{},"K":{}}',make())

    def test_wrong_excerpt_quarantined(self):
        d=make()
        m=reply(d)
        m['K']['omissions']=[dict(source_id='S2',participant_id='R2',quote='I only use apps.',
                                   view='Preference',risk='Risk',test='Test')]
        r=core.results(d,core.structured(json.dumps(m),d))[0]
        self.assertEqual(r['rejected'][0]['reason'],'quote_source_mismatch')
        self.assertNotIn('S2',[v['source_id'] for v in r['views']])

    def test_replay_and_change_detected(self):
        d=make()
        def fake(prompt,log,**kwargs):
            self.assertEqual(json.loads(prompt).keys(),{'cases','answers'})
            self.assertNotIn('expected_',prompt)
            log.update(request_attempted=True,models_reported=['unit-test'])
            return json.dumps(reply(d))
        with patch.object(core.cli,'invoke',side_effect=fake):
            audit=core.analyze(d,'live',{})
        audit['sha256']=core.files()
        core.verify(audit)
        for k in ('rows','study','log','sha256'):
            other=deepcopy(audit)
            if k=='rows':
                other[k][0]['verdict']='supported'
            elif k=='study':
                other[k]['answers'][0]['text']='Unrecorded.'
            elif k=='log':
                other[k]['raw_model_text']='{}'
            else:
                other[k]={}
            self.assertRaises(core.Stop,core.verify,other)

    def test_unavailable_model_fails_closed(self):
        with patch.object(core.cli.shutil,'which',return_value=None):
            self.assertRaises(core.Stop,core.analyze,make(),'live',{})

    def test_local_score_keeps_misses_and_denominators(self):
        s=score.compare(core.benchmark(),[{}],False)['repetitions'][0][score.LOCAL]
        self.assertEqual((s['total'],s['quoted'],s['target_count']),(12,4,3))
        self.assertEqual(len(s['verdict_misses'])+s['matches'],12)
        self.assertEqual(s['detected'],3)

    def test_no_partial_repetition(self):
        self.assertRaises(core.Stop,score.compare,core.benchmark(),[{}],True)

    def test_six_synthetic_requests_use_only_inputs(self):
        d=core.benchmark()
        def fake(prompt,log,*,system,seconds):
            self.assertEqual(json.loads(prompt),{k:d[k] for k in ('answers','cases')})
            log.update(request_attempted=True,models_reported=['test-model'],cli_flags=[])
            responses=reply(d)
            if system!=core.SYSTEM:
                responses={k:{f:v[f] for f in ['verdict','citation']} for k,v in responses.items()}
            return json.dumps(responses)
        with patch.object(core.cli,'invoke',side_effect=fake) as m,patch.object(core,'save') as save,contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(score.main(['--live']),0)
            self.assertEqual(m.call_count,6)
            audit=save.call_args.args[0]
        self.assertEqual(len(audit['scores']['repetitions']),3)
        self.assertIsNone(audit['scores']['repetitions'][0][score.A]['detected'])
        audit['trials'][0][score.B]['raw_model_text']='{}'
        self.assertRaises(core.Stop,score.compare,d,audit['trials'],True)


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(dir=core.ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)
        private=patch.object(core,'PRIVATE',self.folder)
        private.start()
        self.addCleanup(private.stop)
        redirect=contextlib.redirect_stdout(io.StringIO())
        redirect.__enter__()
        self.addCleanup(redirect.__exit__,None,None,None)

    def test_self_contained_audit_and_html(self):
        audit,p=core.execute(make(),'offline','Test run',local=True)
        self.assertTrue((p.parent/'RUN_LOG.md').exists())
        self.assertIn(p.name,(p.parent/'RUN_LOG.md').read_text())
        page=p.with_suffix('.html').read_text()
        embedded=page.split('id="data" type="application/json">')[1].split('</script>')[0]
        self.assertEqual(json.loads(embedded),core.parse(p.read_bytes()))
        core.verify(audit)
        self.assertEqual(core.main(['--verify',str(p)]),0)

    def test_failed_input_withholds_output(self):
        self.assertRaises(core.Stop,core.execute,{'malformed':True},'offline','test',True)
        self.assertFalse(list(self.folder.glob('*.html')))
        self.assertEqual('stopped',json.loads(next(self.folder.glob('*.json')).read_bytes())['status'])

    def browser(self):
        srv=app.server(core.analyze(make(),'offline',{}))
        thread=threading.Thread(target=srv.serve_forever,kwargs={'poll_interval':0.02},daemon=True)
        thread.start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        def request(method='GET',path='/',body=None,token=srv.token):
            conn=HTTPConnection(srv.address,timeout=4)
            conn.request(method,path,body,{'Content-Type':'application/json','X-Review-Token':token,
                         'Origin':'http://'+srv.address})
            response=conn.getresponse()
            status,raw=response.status,response.read()
            conn.close()
            return status,raw
        return request

    def test_local_server_from_inputs_to_report(self):
        fetch=self.browser()
        self.assertIn(b'Edit study',fetch()[1])
        status,raw=fetch(path='/inputs')
        self.assertEqual(len(json.loads(raw)['cases']),12)
        d=make()
        status,raw=fetch('POST','/import',json.dumps(d))
        self.assertEqual(json.loads(raw),d)
        body=json.dumps(dict(data=d,mode='offline',consent=False))
        status,raw=fetch('POST','/analyze',body)
        self.assertEqual(status,200)
        result=json.loads(raw)['audit']
        self.assertEqual(result['checked'],3)
        core.verify(result)
        self.assertTrue((self.folder/result['audit_file']).with_suffix('.html').is_file())

    def test_saved_browser_replay_uses_original_records(self):
        fetch=self.browser()
        with patch.object(core.cli,'invoke') as send:
            status,raw=fetch('POST','/analyze',json.dumps(dict(
                mode='saved',data=core.benchmark(),consent=False)))
            self.assertEqual(status,200)
            audit=json.loads(raw)['audit']
            self.assertEqual((audit['checked'],audit['expected']),(180,180))
            self.assertEqual(audit['log']['changed_verdicts'],['T05'])
            self.assertEqual(audit['log']['new_model_calls'],0)
            self.assertEqual(audit['log']['original_agreement']['frozen_v2'],
                             {'direct':11,'validator':12,'total':12})
            rows=score.keyed(audit['rows'])
            self.assertEqual(rows['T05']['citation'],'wrong_participant')
            self.assertEqual(rows['T12']['citation'],'exact_match')
            self.assertEqual([rows[k]['verdict'] for k in ('T05','T12')],['insufficient_evidence']*2)
            self.assertEqual(set(audit['log']['reference_details']['T05']['sources']),
                             {'E-P01-Q2','E-P05-Q2'})
            core.verify(audit)
            audit['log']['reference_details']['T05']['rationale']='Edited'
            self.assertRaises(core.Stop,core.verify,audit)
            send.assert_not_called()

    def test_saved_browser_rejects_changed_interviews(self):
        fetch=self.browser()
        data=core.benchmark()
        data['answers'][0]['text']='Changed'
        with patch.object(core.cli,'invoke') as send:
            status,raw=fetch('POST','/analyze',json.dumps(dict(
                mode='saved',data=data,consent=False)))
            self.assertEqual(status,400)
            self.assertIn('exact frozen inputs',json.loads(raw)['error'])
            self.assertFalse(list(self.folder.glob('*.html')))
            send.assert_not_called()

    def test_browser_refuses_missing_consent(self):
        fetch=self.browser()
        with patch.object(core.cli,'invoke') as send:
            body=json.dumps(dict(data=make(),mode='live',consent=False))
            self.assertEqual(fetch('POST','/analyze',body)[0],400)
            self.assertEqual(fetch('POST','/analyze',body,'bad')[0],403)
            self.assertEqual(fetch(path='/files')[0],404)
            send.assert_not_called()

    def test_browser_rejects_duplicate_keys(self):
        self.assertEqual(self.browser()('POST','/import','{"answers":1,"answers":2}')[0],400)


if __name__=='__main__':
    unittest.main()
