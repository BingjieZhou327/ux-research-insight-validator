"""Post-run sensitivity check. Read one existing pair. Never invoke a model."""

import argparse
import html
import re
import sys
import webbrowser
from pathlib import Path
from string import Template

from scripts import paired_eval as pair, reference_version as ref, score_pair
from scripts.pilot import ROOT, record_run
from scripts.semantic_probe import Stop, require

TEMPLATE = Path(__file__).with_name('pair_review.html')
LOG = ROOT / 'reports/paired-terminal.txt'


def paths(log):
    require(log.is_file() and not log.is_symlink() and not log.parent.is_symlink(),
            'Use the original terminal capture.')
    names = re.findall(r'^Audit: reports/((?:pair|score)-[0-9]{8}T[0-9]{12}Z\.json)$',
                       log.read_text(encoding='utf-8'), re.M)
    require(len(names) == 2 and names[0].startswith('pair-') and names[1].startswith('score-'),
            'Expected exactly one live pair and one score.')
    files = [log.parent / n for n in names]
    require(all(f.is_file() and not f.is_symlink() for f in files), 'Missing or linked audit.')
    return files


def compare(cases, predictions, old, new):
    frozen = score_pair.metrics(cases, predictions, new)
    draft = score_pair.metrics(cases, predictions, old)
    before = {r['case_id']: r for r in old}
    changed = [r['case_id'] for r in new
               if r['expected_verdict'] != before[r['case_id']]['expected_verdict']]
    stable = [c['case_id'] for c in cases if c['case_id'] not in changed]
    views = {}
    for name, version in [('frozen_v2', frozen), ('original_draft', draft)]:
        views[name] = {a: row['verdict'] for a, row in version['summary'].items()}
        views[name]['total'] = version['cases']
    views['unchanged_verdicts'] = {a: sum(rows[k]['verdict_match'] for k in stable)
                                   for a, rows in frozen['per_case'].items()}
    views['unchanged_verdicts']['total'] = len(stable)
    return views, changed


def check_saved(saved, actual):
    require(all(k in saved and saved[k] == v for k, v in actual.items()),
            'Score and replay disagree. Keep both original files.')


def audit_pair(p, s):
    actual = score_pair.score(p)
    check_saved(pair.parse(s.read_bytes()), actual)
    run = pair.parse(p.read_bytes())
    require(pair.sha(p.read_bytes()) == actual['pair_sha256'], 'Pair changed during review.')
    data = pair.inputs()
    predictions, comparable = score_pair.replay(run, data)
    frozen, _ = ref.verify()
    original = pair.parse((pair.BASE / 'reference/ground_truth.json').read_bytes())['labels']
    views, changed = compare(data['cases'], predictions, original, frozen)
    refs = {x['case_id']:x for x in frozen}
    old = {x['case_id']:x['expected_verdict'] for x in original}
    records = []
    for case in data['cases']:
        k = case['case_id']
        row = refs[k]
        v = predictions['validator'][k]
        sources = list(dict.fromkeys([e['source_id'] for e in row['expected_evidence']] +
                                    row['additional_relevant_source_ids'] + v['matched_sources'] +
                                    v['support'] + v['counter']))
        records.append(dict(case_id=k, finding=case['finding'], original=old[k],
                            frozen=row['expected_verdict'], citation=row['expected_citation_status'],
                            rationale=row['rationale'], direct=predictions['direct'][k],
                            validator=v, sources=sources))
    return dict(status='reviewed', analysis='post_hoc_reference_sensitivity',
                new_model_calls=0, pair_file=p.name, score_file=s.name,
                pair_sha256=actual['pair_sha256'], same_single_model=comparable,
                models={k:v['models_reported'] for k, v in run['arms'].items()},
                views=views, changed_verdicts=changed, summary=actual['summary'],
                quoted=actual['quoted'], records=records,
                turns={x['source_id']:x['text'] for x in data['answers']})


def describe(out):
    lines = ['Offline replay matches the saved score | no new model calls']
    for r in out['records']:
        if r['case_id'] in out['changed_verdicts']:
            lines.append(f"{r['case_id']} | draft {r['original']} -> frozen {r['frozen']}")
            for arm in ('direct', 'validator'):
                lines.append(f"  {arm} | {r[arm]['verdict']} | {r[arm]['citation']}")
    for name, counts in out['views'].items():
        n = counts['total']
        lines.append(f"{name} | direct {counts['direct']}/{n} | validator {counts['validator']}/{n}")
    lines.append('Frozen v2 is primary. The other two rows are post-hoc checks only.')
    return lines


def show(x):
    return html.escape(str(x).replace('_', ' '))


def case_html(r, turns, changed):
    k = r['case_id']
    diff = r['direct']['verdict'] != r['validator']['verdict']
    badge = 'Reference revised' if changed else 'Methods differ' if diff else 'Same verdict'
    rows = ''
    for name, v, c in [('Direct', r['direct']['verdict'], r['direct']['citation']),
                       ('Validator', r['validator']['verdict'], r['validator']['citation']),
                       ('Frozen v2', r['frozen'], r['citation'])]:
        rows += f'<tr><th>{name}</th><td>{show(v)}</td><td>{show(c)}</td></tr>'
    sources = ''.join(f'<blockquote><code>{show(s)}</code>{html.escape(turns[s])}</blockquote>'
                      for s in r['sources'])
    if not sources:
        sources = '<p>No linked excerpt. Check the full interviews before drawing a conclusion.</p>'
    previous = f'<p>Original draft verdict: <b>{show(r["original"])}</b></p>' if changed else ''
    body = f"""<summary><code>{show(k)}</code><span>{html.escape(r['finding'])}</span>
    <small>{badge}</small></summary><div class="inside"><div class="grid"><div>
    <table><thead><tr><th>Method</th><th>Verdict</th><th>Quotation</th></tr></thead>
    <tbody>{rows}</tbody></table>{previous}<h4>Reference rationale</h4>
    <p>{html.escape(r['rationale'])}</p></div><div><h4>Selected source text</h4>{sources}
    <p class="sub">From the reference links and Validator matches. No reasoning was collected
    from the direct method.</p></div></div></div>"""
    return ('<details open>' if changed or diff else '<details>') + body + '</details>'


def render(out, name):
    views = out['views']
    total = views['frozen_v2']['total']
    changed = out['changed_verdicts']
    table = ''
    for key, label in [('frozen_v2','Frozen v2 · primary'), ('original_draft','Original draft'),
                       ('unchanged_verdicts','Unchanged verdicts only')]:
        a = views[key]
        n = a['total']
        delta = a['validator'] - a['direct']
        table += (f'<tr><th>{label}</th><td>{a["direct"]}/{n}</td>'
                  f'<td>{a["validator"]}/{n}</td><td>{delta:+d}</td></tr>')
    records = sorted(out['records'], key=lambda r: r['case_id'] not in changed)
    cards = ''.join(case_html(r, out['turns'], r['case_id'] in changed) for r in records)
    models = ('Same reported model · ' + show(out['models']['direct'][0])
              if out['same_single_model'] else 'Model identity differs or is unconfirmed')
    d, v = out['summary']['direct'], out['summary']['validator']
    return Template(TEMPLATE.read_text(encoding='utf-8')).substitute(
        models=models, rows=table, cards=cards, total=total, q=out['quoted'],
        dq=d['quote'], vq=v['quote'], db=d['both'], vb=v['both'],
        changed=', '.join(map(show, changed)) or 'None', pair=html.escape(out['pair_file']),
        score=html.escape(out['score_file']), report=html.escape(name))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--open', action='store_true')
    launch = parser.parse_args().open
    command = 'python3 -m scripts.review_pair' + (' --open' if launch else '')
    files = [Path(__file__), TEMPLATE, Path(score_pair.__file__), Path(ref.__file__)]
    try:
        p, s = paths(LOG)
        result = audit_pair(p, s)
        lines = describe(result)
        files.extend([LOG, p, s])
    except (ValueError, OSError, TypeError, KeyError, AttributeError, RecursionError) as exc:
        reason = str(exc) if isinstance(exc, Stop) else 'Check the original pair, score and frozen files.'
        result = dict(status='stopped', reason=reason)
        lines = ['STOP: ' + reason, 'No comparison issued.']
    ok = result['status'] == 'reviewed'
    made = []

    def page(audit, filename):
        made.append(ROOT / 'reports' / Path(filename).with_suffix('.html'))
        return render(audit, filename)

    record_run('sensitivity', command, 'Post-hoc reference sensitivity', files,
               result, lines, render_html=page if ok else None, include_pilot=False)
    if launch and ok:
        webbrowser.open(made[0].as_uri())
    return int(not ok)


if __name__ == '__main__':
    sys.exit(main())
