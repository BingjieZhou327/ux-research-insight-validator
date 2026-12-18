"""Supplemental comparison. The original paired experiment stays untouched."""
import argparse
import sys
from pathlib import Path
from scripts import insight as run, insight_rules as rules, paired_eval as pair, reference_version as ref
from scripts.insight import require

# Scoring vocabulary only. No labels or evaluation prompts are read by insight_rules.
OMISSION_KEYS={'schedule fit':'schedule','public transit access':'transit','venue accessibility':'access'}
A='A_direct'
B='B_structured'
C='C_python_on_B'
LOCAL='local_rules'
SCHEMA='tonightly.supplement.v1'


def measure(data, predictions, reference, views=None):
    labels={x['case_id']:x for x in reference}
    ids=[c['case_id'] for c in data['cases']]
    require(set(ids)==predictions.keys()==labels.keys() and len(labels)==len(reference),
            'Cannot score incomplete or different rosters.')
    verdict_misses,quote_misses,items=[],[],[]
    quoted=0
    details={}
    for case in data['cases']:
        cid=case['case_id']
        row, pred=labels[cid],predictions[cid]
        if pred['verdict'] != row['expected_verdict']:
            verdict_misses.append(cid)
        if case['claimed_citations']:
            quoted+=1
            if pred['citation'] != row['expected_citation_status']:
                quote_misses.append(cid)
        details[cid]=dict(verdict=pred['verdict'],citation=pred['citation'],
                          expected=row['expected_verdict'],expected_citation=row['expected_citation_status'])
        if views is not None:
            for item in row['expected_omitted_perspectives']:
                key=OMISSION_KEYS[item['perspective']]
                found=any(v['source_id']==item['source_id'] and key in rules.topics(v['view'])
                          and key in rules.topics(v['quote']) for v in views[cid])
                items.append(dict(case_id=cid,**item,detected=found))
    v,q=len(ids)-len(verdict_misses),quoted-len(quote_misses)
    missing=sum(x['detected'] for x in items) if views is not None else None
    return dict(matches=v,total=len(ids),quote_matches=q,quoted=quoted,verdict_misses=verdict_misses,
                quote_misses=quote_misses,detected=missing,target_count=len(items) if views is not None else None,
                omissions=items if views is not None else None,per_case=details,
                meets_targets=(v>=10 and q==quoted and missing==len(items)) if items else None)


def keyed(rows):
    return {r['case_id']:r for r in rows}


def compare(data, trials, live):
    require(len(trials)==(3 if live else 1) and data==run.benchmark(),'Incomplete run or inputs changed.')
    prepared=[]
    for i,t in enumerate(trials):
        if live:
            require(t.keys()=={A,B},'Both responses are required per repetition.')
            for arm in (A,B):
                log=t[arm]
                require(log['system_prompt']==(run.SYSTEM if arm==B else pair.SYSTEMS['direct'])
                        and log['input_json']==run.payload(data) and log['input_sha256']==pair.sha(run.payload(data).encode())
                        and log['response_sha256']==pair.sha(log['raw_model_text'].encode())
                        and log['request_attempted'] is True and log['arm']==('direct' if arm==A else 'structured'),
                        'Recorded prompt or reply differs.')
            direct=pair.response(t[A]['raw_model_text'],data,'direct')
            structured=run.structured(t[B]['raw_model_text'],data)
            assembled=keyed(run.results(data,structured))
            # B records the model's omission claims. C filters excerpt provenance and adds local cues.
            prepared.append({A:(direct,None),B:(structured,{k:r['omissions'] for k,r in structured.items()}),
                             C:(assembled,{k:r['views'] for k,r in assembled.items()})})
        else:
            require(t=={},'Unexpected reply in offline test.')
            assembled=keyed(run.results(data))
            prepared.append({LOCAL:(assembled,{k:r['views'] for k,r in assembled.items()})})
    # Only the offline scorer reads the frozen reference. No effect on collected calls.
    refs,_=ref.verify()
    scores=[]
    for group in prepared:
        scores.append({arm:measure(data,rows,refs,views) for arm,(rows,views) in group.items()})
    drift={arm:[c['case_id'] for c in data['cases']
        if len({trial[arm]['per_case'][c['case_id']]['verdict'] for trial in scores})>1] for arm in scores[0]} if live else None
    same_model=None
    if live:
        names=[v['models_reported'] for t in trials for v in t.values()]
        same_model=all(len(n)==1 and n==names[0] for n in names)
    return dict(repetitions=scores,verdict_drift=drift,same_model_reported=same_model,
                reference_digest=ref.MERGED,analysis='Exploratory. These examples informed rule development.',
                omission_rule='Source ID plus topic cue in view and excerpt. Only C and local enforce exact provenance. A did not request omissions.',
                limitations='Small synthetic set. Source and topic overlap do not prove semantic fidelity. C reuses B and adds checks and local cues.')


def break_attempt(data):
    # This mutation is independent of all measured predictions.
    c=next(c for c in data['cases'] if c['case_id']=='T05')
    sid='E-P05-Q2'
    labels={a['source_id']:'context' for a in data['answers']}
    labels[sid]='support'
    demo=dict(answers=data['answers'],cases=[c])
    original=pair.response(pair.encode({c['case_id']:labels}),demo,'validator')[c['case_id']]
    mutation=dict(verdict=original['verdict'],citation=original['citation'],relations=labels,omissions=[],edit='')
    row=rules.assemble(data,c,{a['source_id']:a for a in data['answers']},mutation)
    require(original['verdict']=='supported' and row['verdict']=='insufficient_evidence'
            and row['citation']=='wrong_participant' and not row['support'],'Attribution regression.')
    return dict(simulation_only=True,case_id=c['case_id'],falsely_supported_by=sid,
                legacy=original['verdict'],rechecked=row['verdict'],citation=row['citation'])


def describe(result, probe):
    lines=['Supplemental | synthetic | post-hoc | frozen v2 agreement']
    for i,rep in enumerate(result['repetitions'],1):
        for arm,m in rep.items():
            omissions='not collected' if m['detected'] is None else f"{m['detected']}/{m['target_count']}"
            lines.append(f"Run {i} | {arm} | verdict {m['matches']}/{m['total']} | quoted {m['quote_matches']}/{m['quoted']} | omission cues {omissions}")
            lines.append('Verdict misses | '+(', '.join(m['verdict_misses']) or 'none'))
            if m['omissions']:
                lines.extend(f"{x['case_id']} | {x['source_id']} | {x['perspective']} | "+('found' if x['detected'] else 'missed') for x in m['omissions'])
    if result['verdict_drift'] is not None:
        for k,v in result['verdict_drift'].items():
            lines.append('Changed verdicts | '+k+' | '+(', '.join(v) or 'none'))
        lines.append('Same single model reported | '+str(result['same_model_reported']))
    lines.extend([f"SIMULATION ONLY | {probe['case_id']} | {probe['legacy']} -> {probe['rechecked']} | {probe['citation']}",
                  'Coverage measures returned rows. Inspect meaning by hand.'])
    return lines


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--live', action='store_true',help='Authorize six Claude Code batches on the synthetic frozen inputs')
    group.add_argument('--verify', type=Path,help='Recompute a supplement from saved replies offline')
    args=parser.parse_args(argv)
    command='python3 -m scripts.insight_eval'+(' --live' if args.live else ' --verify [audit]' if args.verify else '')
    trials=[]
    try:
        data=run.benchmark()
        run.controls()
        probe=break_attempt(data)
        if args.verify:
            old=run.parse(args.verify.read_bytes())
            require(old['schema']==SCHEMA and old['status']=='complete' and old['sha256']==run.files()
                    and old['study_sha256']==run.digest(data) and old['probe']==probe and old['mode'] in ('live','offline'),
                    'Stored comparison or code differs.')
            result=compare(data,old['trials'],old['mode']=='live')
            require(result==old['scores'],'Scores differ. Withhold the comparison.')
            run.save(dict(status='replayed',source_sha256=pair.sha(args.verify.read_bytes()),model_calls=0),
                     command,['PASS | supplemental score replay | no model calls'],name='replay',local=True)
            return 0
        if args.live:
            for attempt in range(3):
                trial={}
                trials.append(trial)
                for arm in ((A,B) if attempt%2==0 else (B,A)):
                    print(f"Collecting {attempt+1}/3 | {arm}",flush=True)
                    trial[arm]={}
                    run.request(data,trial[arm],'structured' if arm==B else 'direct')
        else:
            trials.append({})
        stats=compare(data,trials,args.live)
        run.save(dict(schema=SCHEMA,status='complete',mode='live' if args.live else 'offline',
                      study_sha256=run.digest(data),trials=trials,scores=stats,probe=probe),
                 command,describe(stats,probe),name='supplement')
        return 0
    except run.ERRORS as exc:
        reason=str(exc) if isinstance(exc,run.Stop) else 'Comparison stopped. Inspect the files and command.'
        run.save(dict(schema=SCHEMA,status='stopped',reason=reason,attempts=trials,scored=False),
                 command,['STOP | '+reason,'No supplemental score.'],name='supplement',local=bool(args.verify))
        return 1


if __name__=='__main__':
    sys.exit(main())
