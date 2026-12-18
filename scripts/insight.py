"""Review confirmed interview claims. CLI input and public examples are synthetic."""
import argparse
import json
import subprocess
import sys
import webbrowser
from datetime import datetime, timezone
from pathlib import Path

from scripts import insight_rules as rules, paired_eval as pair, semantic_probe as cli
from scripts.pilot import ROOT
from scripts.study_match import Finder, generalize
from scripts.insight_rules import Stop, require, parse, clean, exact, ident, string

EXAMPLE = ROOT / 'data/development/insight_demo.json'
TEMPLATE = Path(__file__).with_suffix('.html')
PRIVATE = ROOT / 'data/private/insights'
MAX_BYTES = 750_000
SCHEMA = 'tonightly.insight.v1'
SYSTEM = pair.COMMON + """
Inspect every answer first. Use speaker, wording, conditions and scope. For explicit attribution
only the named speaker's exact words establish that quotation. A different speaker's similar
preference is context. A wrong attribution alone is insufficient_evidence. Count a turn as
support only as part of a sufficient set for the whole claim. Use counter only for
explicitly conflicting content. For a universal claim an explicit exception is counter.
A true quote alone cannot prove an additional inference. For each finding return exactly
{"verdict":"...","citation":"...","relations":{"each source_id":"support|counter|context"},
"omissions":[{"participant_id":"...","source_id":"...","quote":"...","view":"...",
"risk":"...","test":"..."}],"edit":"..."}.
Give a single label per source in relations. Give a single citation status for the first
fault, or exact_match if all match, not_applicable for no claimed citations,
wrong_participant if only someone else said it, wrong_source if the speaker said it elsewhere,
not_found if absent. In omissions include only material overlooked qualifications or distinct
viewpoints on this finding, including a lone voice. Copy a contiguous exact excerpt and its
real IDs. Use a short topic label for view, a hypothetical product risk and an actionable
usability task for test. Return [] for no omission. Write a brief conservative suggested edit
or a follow-up question without inventing observations. Use no identifying details.
"""


def digest(value):
    return pair.sha(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())


def read(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= MAX_BYTES,
            'Choose a regular synthetic JSON file smaller than 750 KB.')
    value = clean(parse(path.read_text(encoding='utf-8-sig')))
    require(value['data_type']=='synthetic','Use the browser session for de-identified studies.')
    return value


def benchmark():
    return clean(dict(data_type='synthetic', title='Tonightly · Frozen inputs', **pair.inputs()))


def payload(data):
    # Never pass proposal assumptions, reference labels, prior results or review notes.
    def select(row,keys):
        return {k:v for k,v in row.items() if k in keys}
    return pair.encode(dict(answers=[select(t,('source_id','participant_id','text','question')) for t in data['answers']],
                            cases=[select(c,('case_id','finding','claimed_citations')) for c in data['cases']]))


def structured(raw, data):
    require(isinstance(raw, str) and len(raw) <= 400_000, 'Unexpected model reply size.')
    body = raw.strip()
    if body[:3] == chr(96)*3 and body.endswith(chr(96)*3):
        header, _, body = body.partition('\n')
        require(header.lower().strip() in (chr(96)*3, chr(96)*3+'json'), 'Expected JSON.')
        body = body[:-3].strip()
    docs = parse(body)
    roster = {c['case_id'] for c in data['cases']}
    require(isinstance(docs, dict) and docs.keys() == roster, 'Missing or unexpected finding. No partial review.')
    expected = {a['source_id'] for a in data['answers']}
    for obj in docs.values():
        exact(obj, ('verdict','citation','relations','omissions','edit'))
        require(obj['verdict'] in rules.STATUSES and obj['citation'] in rules.CITATIONS,
                'Unknown model decision.')
        links = obj['relations']
        require(isinstance(links, dict) and links.keys() == expected and
                all(r in ('support','counter','context') for r in links.values()),
                'All source IDs need a valid relation. No partial review.')
        string(obj['edit'], 1500)
        require(isinstance(obj['omissions'], list) and len(obj['omissions']) <= len(expected)*3,
                'Unexpected omission list.')
        for v in obj['omissions']:
            exact(v, ('source_id','participant_id','quote','view','risk','test'))
            ident(v['source_id'])
            ident(v['participant_id'])
            for k in ('quote','view','risk','test'):
                string(v[k])
    return docs


def request(data, log, arm='structured'):
    require(data['data_type']=='synthetic','Private studies cannot use cloud inference.')
    prompt = payload(data)
    system = SYSTEM if arm == 'structured' else pair.SYSTEMS['direct']
    require(arm in ('structured','direct') and len(prompt.encode()) <= 100_000 and
            len(data['answers'])*len(data['cases']) <= 250,
            'Live batch limit exceeded. Reduce findings, keeping all interview answers.')
    log.update(system_prompt=system, input_json=prompt, input_sha256=pair.sha(prompt.encode()),
               request_attempted=False, arm=arm)
    raw = cli.invoke(prompt, log, system=system, seconds=360)
    require(isinstance(raw, str), 'Unrecognized reply.')
    log['response_sha256'] = pair.sha(raw.encode())
    require(not rules.RISK.search(raw), 'Sensitive pattern in reply. Text withheld.')
    docs = structured(raw, data) if arm == 'structured' else pair.response(raw, data, arm)
    log['raw_model_text'] = raw
    require(log.get('request_attempted') is True, 'Missing request record.')
    return docs


def results(data, docs=None):
    index = {a['source_id']:a for a in data['answers']}
    if docs is not None:
        require(docs.keys() == {c['case_id'] for c in data['cases']}, 'Incomplete case list.')
    rows = [rules.assemble(data,c,index,docs[c['case_id']] if docs is not None else None)
            for c in data['cases']]
    require(all(row['relations'].keys()==index.keys() for row in rows), 'Incomplete source matrix.')
    if 'extraction' in data or data['data_type']=='deidentified':
        finder = Finder(index)
        for row in rows:
            generalize(row,index,finder)
    return rows


def saved(data, log):
    """Keep the prior predictions separate from the newly derived checks."""
    from scripts import review_pair
    require(data == benchmark(), 'Recorded evidence belongs to the exact frozen inputs.')
    p,s = review_pair.paths(review_pair.LOG)
    require((p.name,s.name)==('pair-20261217T215239014048Z.json','score-20261217T215239062610Z.json'),
            'This mode requires the original paired run in the full checkout.')
    old = review_pair.audit_pair(p,s)
    require(old['same_single_model'] and all('mock' not in key.lower() for arm in old['models'].values() for key in arm),
            'Cannot confirm the saved model identity.')
    require(old['pair_sha256']=='874cfffdc0270c4a6131ed64134216fc234e14e30e58f16b3535867f96a4b451'
            and pair.sha(s.read_bytes())=='7761019b005b116dc81269f35782d97b3e022e8e7ec7653375844b7b17464cd5',
            'The original paired record changed.')
    expected={c['case_id'] for c in data['cases']}
    require({r['case_id'] for r in old['records']}==expected and
            all(r['validator']['turns_checked']==len(data['answers']) for r in old['records']),
            'The original evidence matrix is incomplete.')
    # Historical explanations are read only during replay, outside the inference path.
    details={r['case_id']:{k:r[k] for k in ('direct','frozen','original','rationale','sources')}
             for r in old['records']}
    log.update(reference_details=details, comparison=old['summary'], quoted=old['quoted'],
               changed_verdicts=old['changed_verdicts'], new_model_calls=0,
               pair_file=p.name,score_file=s.name,pair_sha256=old['pair_sha256'],
               score_sha256=pair.sha(s.read_bytes()),models=old['models'],original_agreement=old['views'])
    rows = {r['case_id']:r['validator'] for r in old['records']}
    return {k:dict(verdict=r['verdict'], citation=r['citation'],omissions=[],edit=None,
                   relations={a['source_id']:('support' if a['source_id'] in r['support'] else
                   'counter' if a['source_id'] in r['counter'] else 'context') for a in data['answers']})
            for k,r in rows.items()}


def controls():
    """Runtime controls catch a disabled attribution guard or permissive roster parser."""
    d = clean(dict(data_type='synthetic',answers=[
        dict(source_id='s1',participant_id='K1',text='I like books.'),
        dict(source_id='s2',participant_id='K2',text='I like music.')],
        cases=[dict(case_id='x',finding='K1 said, "I like music."',
                    claimed_citations=[dict(participant_id='K1',quote='I like music.')])]))
    obj = dict(verdict='supported',citation='wrong_participant',relations={'s1':'context','s2':'support'},
               omissions=[],edit='Check speaker.')
    row = results(d,{'x':obj})[0]
    require(row['citation']=='wrong_participant' and row['verdict']=='insufficient_evidence'
            and row['support']==[], 'Speaker control failed. No report.')
    del obj['relations']['s1']
    try:
        structured(pair.encode({'x':obj}),d)
    except Stop:
        return
    raise Stop('Coverage control failed. No report.')


def analyze(data, mode, log):
    require(mode in ('offline','saved','live'), 'Choose a supported review mode.')
    data = clean(data)
    require(mode=='offline' or data['data_type']=='synthetic', 'Use offline checks with de-identified data.')
    controls()
    require(len(payload(data).encode()) <= MAX_BYTES, 'Study too large.')
    docs = None
    if mode == 'live':
        docs = request(data,log)
    elif mode == 'saved':
        docs = saved(data,log)
    rows = results(data, docs)
    return dict(schema=SCHEMA, mode=mode, status='complete', study=data, study_sha256=digest(data),
                checks={'input_contract':'passed','attribution_control':'passed','coverage_control':'passed'},
                rows=rows, rows_sha256=digest(rows), log=log, human_review_required=True,
                checked=sum(len(r['relations']) for r in rows),
                expected=len(data['answers'])*len(data['cases']))


def files():
    names = ['scripts/study_files.py','scripts/study_import.py','scripts/study_match.py','scripts/studio.html',
             'citation_checker.py','scripts/pilot.py','scripts/paired_eval.py','scripts/semantic_probe.py',
             'scripts/full_scan.py','scripts/insight.py','scripts/insight_rules.py','scripts/insight.html',
             'scripts/insight_eval.py','scripts/insight_app.py','scripts/reference_version.py',
             'scripts/check_review.py','scripts/review_pair.py','scripts/score_pair.py','scripts/insight_check.py','scripts/evidence_gate.py','start.py']
    return {n:pair.sha((ROOT/n).read_bytes()) for n in names}


def verify(audit, *, resume=False):
    controls()
    require(audit['checks']=={'input_contract':'passed','attribution_control':'passed','coverage_control':'passed'},
            'Control record differs.')
    manifest=files()
    # A browser workspace from the preceding desktop build may reopen after
    # this navigation change. Accept only its exact manifest and unchanged
    # processing modules. Recompute the entire study and all evidence below.
    # Command-line verification still requires an exact source match.
    previous = (resume and isinstance(audit['sha256'],dict)
                and digest(audit['sha256'])=='fc28bb22bda585bfb39f109809c75af19d2c4b39363098bbc58a12a1badf09c8'
                and audit['sha256'].keys()==manifest.keys()
                and all(audit['sha256'][n]==h for n,h in manifest.items()
                        if n not in ('scripts/insight.html','scripts/studio.html',
                                     'scripts/insight.py','scripts/insight_app.py')))
    require(audit['schema']==SCHEMA and audit['status']=='complete'
            and (audit['sha256']==manifest or previous),
            'Review or source version differs. Use the matching code.')
    data, log = clean(audit['study']), audit['log']
    mode = audit['mode']
    require(mode=='offline' or data['data_type']=='synthetic','Incompatible study method.')
    require(data==audit['study'] and digest(data)==audit['study_sha256'] and mode in ('offline','saved','live'),
            'Study or mode changed.')
    docs = None
    if mode == 'live':
        raw = log['raw_model_text']
        require(log['arm']=='structured' and not rules.RISK.search(raw), 'Recorded response cannot be used.')
        require(log['input_json']==payload(data) and log['system_prompt']==SYSTEM and
                log['input_sha256']==pair.sha(payload(data).encode()) and log['request_attempted'] is True
                and log['response_sha256']==pair.sha(raw.encode()), 'Reply or prompt drift.')
        docs = structured(raw,data)
    elif mode == 'saved':
        fresh = {}
        docs = saved(data,fresh)
        require(fresh==log, 'The saved pair changed.')
    else:
        require(log=={}, 'Unexpected inference record.')
    rows = results(data,docs)
    require(rows==audit['rows'] and digest(rows)==audit['rows_sha256'] and
            audit['expected']==audit['checked']==len(data['answers'])*len(data['cases'])
            and audit['human_review_required'] is True, 'Recomputed results differ. Withhold this report.')


def html(audit, token=''):
    raw = json.dumps(audit,ensure_ascii=False,separators=(',',':')).replace('&',r'\u0026').replace('<',r'\u003c').replace('>',r'\u003e')
    template = TEMPLATE.read_text(encoding='utf8')
    require(template.count('@@AUDIT@@') == 1, 'Missing report template.')
    if token:
        studio = TEMPLATE.with_name('studio.html').read_text(encoding='utf8')
        # Both the review and the onboarding flow sit below one site header.
        template = template.replace('<main id="desk"', '<main hidden id="desk"', 1)
        before, boundary, after = template.rpartition('</body>')
        require(boundary, 'Missing page boundary.')
        template = before+studio+boundary+after
    return template.replace('@@TOKEN@@',token).replace('@@AUDIT@@',raw)


def save(audit, command, lines, *, local=False, render=False, name='insight'):
    require(audit.get('study',{}).get('data_type','synthetic')=='synthetic', 'Private sessions are memory only.')
    now = datetime.now(timezone.utc)
    dest = PRIVATE if local else ROOT/'reports'
    log = (dest if local else ROOT)/'RUN_LOG.md'
    for d in (dest,*dest.parents):
        if d==ROOT:
            break
        require(not d.is_symlink(), 'Unexpected output directory link.')
    require(not log.is_symlink(), 'Unexpected log link.')
    dest.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = dest / f'{name}-{now:%Y%m%dT%H%M%S%fZ}.json'
    audit.update(time_utc=now.isoformat(),command=command,audit_file=path.name,sha256=files())
    outputs = {path:json.dumps(audit,ensure_ascii=False,indent=2)+'\n'}
    if render:
        outputs[path.with_suffix('.html')] = html(audit)
    lines = list(lines) + ['Audit: '+str(path.relative_to(ROOT))]
    if render:
        lines.append('Report: '+str(path.with_suffix('.html').relative_to(ROOT)))
    text = '\n'.join(lines)
    created=[]
    try:
        for out,body in outputs.items():
            with out.open('x',encoding='utf8') as f:
                created.append(out)
                f.write(body)
        with log.open('a',encoding='utf8') as f:
            f.write(f'\n## {now.isoformat()} — Insight review\n\nCommand: {command}\n\n    '+text.replace('\n','\n    ')+'\n')
    except Exception:
        for out in created:
            out.unlink(missing_ok=True)
        raise
    print(text,flush=True)
    return path


ERRORS=(ValueError, TypeError, AttributeError, KeyError, OSError, RecursionError, subprocess.SubprocessError)


def halt(exc, command, local, log=None):
    reason = str(exc) if isinstance(exc,Stop) else 'Check the input format, files and installation.'
    record = dict(schema=SCHEMA,status='stopped',reason=reason,no_results=True,
                  request_attempted=bool(log and log.get('request_attempted')))
    if log and 'response_sha256' in log:
        record['response_sha256']=log['response_sha256']
    save(record,command,['STOP | '+reason,'No findings or score issued.'],local=local)
    return reason


def execute(data, mode, command, local=False):
    log={}
    try:
        audit=analyze(data,mode,log)
        lines=[f"{mode} | synthetic | {len(audit['rows'])} findings | {audit['checked']}/{audit['expected']} links checked"]
        if not local:
            lines.extend(f"{r['case_id']} | {r['verdict']} | {r['citation']} | {len(r['views'])} review cues" for r in audit['rows'])
        path=save(audit,command,lines,local=local,render=True)
        return audit,path
    except ERRORS as exc:
        raise Stop(halt(exc,command,local,log)) from None


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--input',type=Path,help='Local synthetic JSON. Outputs remain under data/private.')
    g.add_argument('--benchmark',action='store_true',help='Unlabeled frozen inputs')
    g.add_argument('--saved',action='store_true',help='Review the original recorded pair with additional checks')
    g.add_argument('--verify',type=Path,help='Offline replay of an insight audit')
    p.add_argument('--live',action='store_true',help='Send one synthetic batch to signed-in Claude Code')
    p.add_argument('--open',action='store_true')
    a=p.parse_args(argv)
    if a.live and (a.saved or a.verify):
        p.error('Cannot combine replay with live inference.')
    command='python3 -m scripts.insight'+(' --benchmark' if a.benchmark else ' --saved' if a.saved else
                ' --input [local]' if a.input else ' --verify [audit]' if a.verify else '')+(' --live' if a.live else '')+(' --open' if a.open else '')
    local=bool(a.input or a.verify)
    try:
        if a.verify:
            require(a.verify.stat().st_size<32_000_000, 'Audit too large for replay.')
            audit=parse(a.verify.read_bytes())
            verify(audit)
            save(dict(status='replayed',audit_sha256=pair.sha(a.verify.read_bytes()),model_calls=0),command,
                 ['PASS | review reproduced from recorded inputs | no new call'],local=True,name='replay')
            return 0
        data=benchmark() if a.benchmark or a.saved else read(a.input or EXAMPLE)
    except ERRORS as exc:
        halt(exc,command,local)
        return 1
    try:
        _,path=execute(data,'live' if a.live else 'saved' if a.saved else 'offline',command,local)
    except Stop:
        return 1
    if a.open:
        webbrowser.open(path.with_suffix('.html').as_uri())
    return 0


if __name__=='__main__':
    sys.exit(main())
