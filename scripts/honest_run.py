"""Offline evidence checks for the first paired run and a controlled fault injection."""

import subprocess
import sys
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

from scripts import paired_eval as pair, review_pair, score_pair
from scripts.pilot import ROOT, record_run
from scripts.semantic_probe import Stop, require

CASE = 'T05'
SOURCE = 'E-P05-Q2'
LOG = review_pair.LOG


def inject(audit, data, case=CASE, source=SOURCE):
    """Always replay the real pair first. Mutations stay in disposable copies."""
    predictions, _ = score_pair.replay(audit, data)
    text = audit['arms']['validator']['raw_model_text'].strip()
    if text.startswith('```'):
        text = text.partition('\n')[2][:-3].strip()
    original = pair.parse(text)
    require(case in original and source in original[case], 'Missing probe target.')
    broken = deepcopy(original)
    del broken[case][source]
    try:
        pair.response(pair.encode(broken), data, 'validator')
    except Stop as exc:
        require(str(exc) == 'Missing or unexpected source IDs.', 'Unexpected rejection stage.')
    else:
        raise Stop('Incomplete response yielded a verdict.')
    edited = deepcopy(audit)
    edited['arms']['validator']['predictions'][case]['verdict'] = 'changed_after_capture'
    try:
        score_pair.replay(edited, data)
    except Stop as exc:
        require(str(exc) == 'Saved judgments do not match the model response.', 'Unexpected replay stage.')
    else:
        raise Stop('Edited prediction passed replay.')
    # A different failure class: the hypothetical reply is complete but misreads one turn.
    wrong = deepcopy(original)
    wrong[case][source] = 'support'
    require(wrong != original, 'Fault injection would leave the response unchanged.')
    result = pair.response(pair.encode(wrong), data, 'validator')[case]
    return dict(case=case, source=source, missing_relation='rejected', edited_prediction='rejected',
                original_relation=original[case][source], original=predictions['validator'][case]['verdict'],
                injected_relation='support', simulated_verdict=result['verdict'],
                simulated_citation=result['citation'], simulated_rows=result['turns_checked'])


def capture(text, p, s, score):
    """Bind the displayed transcript to both scored files. Never publish extra pasted text."""
    require(text.isascii() and '```' not in text, 'Unexpected terminal capture.')
    lines = text.splitlines()
    require(len(lines) in (18, 19) and lines[10] == 'Audit: reports/' + p.name and
            lines[-1] == 'Audit: reports/' + s.name, 'Terminal capture changed.')
    expected = []
    for arm in ('direct', 'validator'):
        row = score['summary'][arm]
        expected.append(f"{arm} | verdict {row['verdict']}/{score['views']['frozen_v2']['total']} | quoted "
                        f"{row['quote']}/{score['quoted']} | both {row['both']}/{score['views']['frozen_v2']['total']}"
                        f" | mixed {row['mixed']}")
    require(lines[12:14] == expected, 'Terminal counts differ from the offline replay.')
    return '\n'.join(['$ python3 -m scripts.paired_eval --live', *lines[:11],
                      '$ python3 -m scripts.score_pair reports/' + p.name, *lines[11:]])


def evidence():
    commit = pair.preflight()
    p, s = review_pair.paths(LOG)
    for path in (LOG, p, s):
        tracked = subprocess.check_output(['git', 'show', 'HEAD:' + path.relative_to(ROOT).as_posix()],
                                          cwd=ROOT, stderr=subprocess.DEVNULL)
        require(tracked == path.read_bytes(), 'Original run evidence differs from HEAD.')
    report = review_pair.audit_pair(p, s)
    run = pair.parse(p.read_bytes())
    data = pair.inputs()
    rows = [r for r in report['records'] if r['case_id'] == CASE]
    require(len(rows) == 1 and rows[0]['validator']['citation'] == 'wrong_participant'
            and rows[0]['direct']['citation'] == 'wrong_participant'
            and SOURCE in rows[0]['validator']['matched_sources'], 'Recheck the case assumptions.')
    require(report['changed_verdicts'] == [CASE] and report['same_single_model'],
            'This report is specific to the original single-model comparison.')
    require(not any('mock' in m.lower() for m in report['models']['direct']),
            'A test double is not a live comparison.')
    results = inject(run, data)
    transcript = capture(LOG.read_text(encoding='utf-8'), p, s, report)
    return dict(status='complete', analysis_commit=commit, comparison_commit=run['commit'],
                comparison_file=p.name, score_file=s.name, experiment_sha256=report['pair_sha256'],
                model=report['models']['direct'][0], views=report['views'], checks=results,
                summary=report['summary'], quoted=report['quoted'], n_answers=len(data['answers']),
                target=rows[0], texts={k:report['turns'][k] for k in ('E-P01-Q2', SOURCE)},
                new_model_calls=0, human_attestation='not_issued'), transcript, [LOG, p, s]


def markdown(a, transcript, lines):
    d = a['checks']
    r = a['target']
    views = a['views']
    table = []
    for key, label in [('frozen_v2','Frozen v2 (primary)'), ('original_draft','Original draft'),
                       ('unchanged_verdicts','Unchanged verdicts only')]:
        row = views[key]
        n = row['total']
        table.append(f"| {label} | {row['direct']}/{n} | {row['validator']}/{n} |")
    primary, old = views['frozen_v2'], views['original_draft']
    flip = (primary['direct'] - primary['validator']) * (old['direct'] - old['validator']) < 0
    conclusion = ('The ordering reverses under the original draft.' if flip else
                  'The ordering does not reverse under the original draft.')
    total = primary['total']
    return f"""# Tonightly | What changed the result?

The choice of reference verdict for {d['case']} matters. {conclusion}
The primary comparison uses v2, fixed before inference. The other two rows
are exploratory calculations on the same predictions after seeing the score.

| Verdict agreement | Direct Claude | Validator |
|---|---:|---:|
{chr(10).join(table)}

Both calls reported `{a['model']}`. Direct Claude matched the citation status on
{a['summary']['direct']['quote']}/{a['quoted']} quoted cases. The Validator matched
{a['summary']['validator']['quote']}/{a['quoted']}. The prompts differ. The direct
method returns decisions. The Validator requests a relation for each of
{a['n_answers']} answers per case and checks quotation provenance in Python.

## A sentence can be attributed to the wrong person even when their needs overlap

- E-P01-Q2 — “{a['texts']['E-P01-Q2']}”
- E-P05-Q2 — “{a['texts'][SOURCE]}”

Both methods identified the wrong speaker. The direct verdict was
`{r['direct']['verdict']}`. The Validator returned `{r['validator']['verdict']}`.
The original draft treats a demonstrably incorrect attribution as a contradiction.
The revised rule reserves that label for direct substantive counterevidence.
P01 explicitly wanted the full cost. The exact wording about fees belongs to
P05. A researcher can cite P01's own sentence and avoid attributing the extra
wording to P01. The direct method supplied no explanation of its verdict.

## Plausibility checks and deliberate failures

The offline process replayed the saved responses, checked the frozen files
and linked the scores to the original terminal capture. It required a full
matrix of {total} × {a['n_answers']} = {total*a['n_answers']} relations. Coverage
counts returned fields. A complete matrix can still contain bad judgments.

1. Remove {d['source']} from {d['case']} in memory. The parser rejected the
   incomplete answer before issuing a verdict.
2. Alter a saved prediction while leaving the reply unchanged. The offline
   replay rejected the altered record before scoring.
3. In a separate simulation, label {d['source']} as support for {d['case']}
   instead of `{d['original_relation']}`. All {d['simulated_rows']} entries for this case
   remain present. The parser accepted the response and returned
   `{d['simulated_verdict']}` alongside `{d['simulated_citation']}`. This tests
   the aggregation rule with a deliberately wrong relation. The live model
   returned `{d['original']}`. The simulation never enters the score.

**Reviewer action.** For a verbatim attribution, verify the named speaker
against the source even if the semantic result says supported. For a broader
preference, read the person's other answers before drawing a conclusion.
The current checks cannot establish intent outside the interviews.

## Recorded commands and output

The commands below are paired with the original captured stdout. Shell
redirection used to save the output is omitted.

```text
{transcript}
```

### Offline replay and fault injection

```text
$ python3 -m scripts.honest_run
{chr(10).join(lines)}
```

## Scope and provenance

This is a single paired run on synthetic text with one student's review of
AI-assisted references. Instructions, output format and code differ across
arms. The comparison cannot isolate a causal effect, establish broad accuracy
or measure what a real researcher would decide. ChatGPT assisted with this
report and the offline checks. A human must review the evidence and sign
any separate attestation.

- Prediction code commit `{a['comparison_commit']}`
- Analysis code commit `{a['analysis_commit']}`
- [Saved predictions]({a['comparison_file']}) and [v2 score]({a['score_file']})
- [Original terminal capture](paired-terminal.txt) and [comparison plan](../docs/comparison.md)
"""


def main():
    files = [Path(__file__), Path(review_pair.__file__), Path(score_pair.__file__),
             Path(pair.__file__), Path(review_pair.ref.__file__)]
    try:
        require(len(sys.argv) == 1, 'No arguments expected.')
        audit, raw, sources = evidence()
        files.extend(sources)
        result = audit['checks']
        lines = ['PASS | tracked-file screening and saved score replay',
                 'PASS | missing relation blocked before verdict',
                 'PASS | edited prediction blocked before scoring',
                 f"LIMIT | simulated {CASE} | {SOURCE} marked support | "
                 f"{result['simulated_verdict']} + {result['simulated_citation']}",
                 'Original run unchanged. No new model calls. No human attestation.']
        path = ROOT / 'reports' / ('honest-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ.md'))
        with path.open('x', encoding='utf-8') as stream:
            stream.write(markdown(audit, raw, lines))
        files.append(path)
        lines.append('Report: reports/' + path.name)
    except (OSError, ValueError, KeyError, AttributeError, TypeError, IndexError,
            subprocess.SubprocessError) as exc:
        why = str(exc) if isinstance(exc, Stop) else 'Check Git, captured evidence and frozen inputs.'
        audit = dict(status='stopped', reason=why)
        lines = ['STOP: ' + why, 'No new performance claim.']
    record_run('honest', 'python3 -m scripts.honest_run', 'Offline break attempts and limits',
               files, audit, lines, include_pilot=False)
    return int(audit['status'] == 'stopped')


if __name__ == '__main__':
    sys.exit(main())
