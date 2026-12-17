"""Offline scoring of exactly one named, complete v2 comparison audit."""

import argparse
import re
import sys
from pathlib import Path

from scripts import paired_eval as pair, reference_version
from scripts.pilot import ROOT, record_run
from scripts.semantic_probe import Stop, require


def replay(audit, data):
    require(audit['schema'] == 'tonightly.pair.v1' and audit['status'] == 'complete'
            and audit['mode'] == 'live' and audit['scored'] is False
            and audit['manifest_sha256'] == pair.LOCK_SHA, 'Not a completed v2 live pair.')
    prompt = pair.encode(data)
    require(audit['input_json'] == prompt and audit['input_sha256'] == pair.sha(prompt.encode()),
            'Prompt data changed.')
    arms = audit['arms']
    require(arms.keys() == pair.SYSTEMS.keys(), 'Two methods required.')
    output = {}
    for arm, system in pair.SYSTEMS.items():
        saved = arms[arm]
        text = saved['raw_model_text']
        require(saved['system_prompt'] == system and saved['request_attempted'] is True
                and pair.sha(text.encode()) == saved['response_sha256'], 'Prompt or response drift.')
        parsed = pair.response(text, data, arm)
        require(saved['predictions'] == parsed, 'Saved judgments do not match the model response.')
        output[arm] = parsed
    require(arms['direct']['cli_flags'] == arms['validator']['cli_flags'], 'CLI settings differ.')
    names = [set(a['models_reported']) for a in arms.values()]
    comparable = len(names[0]) == 1 and names[0] == names[1]
    return output, comparable


def metrics(cases, outputs, labels):
    ids = [c['case_id'] for c in cases]
    quoted = {c['case_id'] for c in cases if c['claimed_citations']}
    refs = {r['case_id']:r for r in labels}
    require(len(ids) == len(set(ids)) == len(labels) and set(ids) == refs.keys()
            and outputs.keys() == pair.SYSTEMS.keys()
            and all(pred.keys() == refs.keys() for pred in outputs.values()), 'Different case rosters.')
    summary, details = {}, {}
    for arm, preds in outputs.items():
        armrows = {}
        for k in ids:
            ref, pred = refs[k], preds[k]
            v = pred['verdict'] == ref['expected_verdict']
            c = pred['citation'] == ref['expected_citation_status']
            armrows[k] = dict(verdict_match=v, citation_match=c, both_match=v and c,
                              has_quote=k in quoted, needs_review=pred['verdict'] == 'mixed')
        details[arm] = armrows
        summary[arm] = dict(verdict=sum(r['verdict_match'] for r in armrows.values()),
                            quote=sum(armrows[k]['citation_match'] for k in quoted),
                            both=sum(r['both_match'] for r in armrows.values()),
                            mixed=sum(r['needs_review'] for r in armrows.values()))
    direct, validator = details['direct'], details['validator']
    gains = [k for k in ids if validator[k]['verdict_match'] and not direct[k]['verdict_match']]
    losses = [k for k in ids if direct[k]['verdict_match'] and not validator[k]['verdict_match']]
    return dict(cases=len(ids), quoted=len(quoted), summary=summary, per_case=details,
                verdict_gains=gains, verdict_losses=losses)


def score(path):
    require(path.parent.resolve() == (ROOT / 'reports').resolve() and not path.is_symlink()
            and re.fullmatch(r'pair-[0-9]{8}T[0-9]{12}Z\.json', path.name), 'Use a pair audit path.')
    raw = path.read_bytes()
    audit = pair.parse(raw)
    data = pair.inputs()
    for f in pair.CODE + [Path(pair.quotes.__file__), ROOT / 'scripts/pilot.py']:
        require(audit['sha256'][f.resolve().relative_to(ROOT).as_posix()] == pair.sha(f.read_bytes()),
                'Scoring or prediction code changed. Reproduce at the recorded version.')
    predictions, comparable = replay(audit, data)
    labels, _ = reference_version.verify()
    results = metrics(data['cases'], predictions, labels)
    results.update(status='scored', pair_file=path.name, pair_sha256=pair.sha(raw),
                   same_single_model_reported=comparable,
                   merged_labels_sha256=reference_version.MERGED)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('audit', type=Path)
    path = parser.parse_args().audit
    command = 'python3 -m scripts.score_pair '
    files = [Path(__file__), Path(reference_version.__file__), Path(reference_version.review.__file__)]
    try:
        outcome = score(path)
        command += 'reports/' + path.name
        files.append(path)
        n, q = outcome['cases'], outcome['quoted']
        lines = ['Frozen v2 | synthetic reference agreement | no new model call']
        for arm, row in outcome['summary'].items():
            lines.append(f'{arm} | verdict {row["verdict"]}/{n} | quoted {row["quote"]}/{q}'
                         f' | both {row["both"]}/{n} | mixed {row["mixed"]}')
        for name in ('verdict_gains', 'verdict_losses'):
            lines.append(name + ': ' + (', '.join(outcome[name]) or 'none'))
        if not outcome['same_single_model_reported']:
            lines.append('CAUTION: same model unconfirmed. Descriptive results only.')
        lines.append('One paired run. Review mismatches and evidence by hand.')
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as exc:
        command += path.as_posix() if re.fullmatch(r'reports/pair-\d{8}T\d{12}Z\.json', str(path)) else '[redacted]'
        reason = str(exc) if isinstance(exc, Stop) else 'Check audit, code and frozen files.'
        outcome = dict(status='stopped', reason=reason)
        lines = ['STOP: ' + reason, 'No score issued.']
    record_run('score', command, 'Offline paired scoring', files, outcome, lines, include_pilot=False)
    return int(outcome['status'] == 'stopped')


if __name__ == '__main__':
    sys.exit(main())
