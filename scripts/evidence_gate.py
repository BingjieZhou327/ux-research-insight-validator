"""Screen tracked snapshots and replay the recorded comparison. No signature."""

import re
import subprocess
import sys
from pathlib import Path

from scripts import honest_run as honest, paired_eval as pair, review_pair
from scripts.pilot import ROOT, record_run
from scripts.semantic_probe import Stop, require

PATTERNS = (
    rb'-----BEGIN (?:[A-Z0-9]+ )?PRIVATE KEY-----',
    rb'(?:sk-ant-|gh[pousr]_|github_pat_|sk-proj-)[a-zA-Z0-9_-]{16,}',
    rb'(?i)\b(?:api[_-]?key|password|access_token|refresh_token)\b["\x27 ]*[:=]\s*["\x27]?[a-z0-9_./+~-]{12,}',
    rb'(?i)\bBearer\s+[a-z0-9._~-]{16,}',
    rb'(?i)https://[^/\s]+/oauth/authorize\?',
    rb'(?i)[a-z0-9_+.-]+@[a-z0-9.-]+\.[a-z]{2,}\b',
    rb'/(?:Users|home)/[a-zA-Z0-9._-]+/',
)
RULES = [re.compile(pattern) for pattern in PATTERNS]


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, stderr=subprocess.DEVNULL)


def screen_name(name):
    path = Path(name.lower())
    require('private' not in path.parts and not path.name.startswith(('.env', 'tonightly-review-', 'insight-workspace', 'insight-notes',
                                                                  'insight-brief', 'insight-review', 'local-study'))
            and path.suffix not in {'.key', '.pem', '.p12', '.pfx', '.kdbx'}
            and path.name not in {'id_rsa', 'id_ed25519', 'credentials.json', '.netrc'},
            'Sensitive file name detected. Inspect Git locally.')


def screen(raw):
    require(b'\x00' not in raw and not any(r.search(raw) for r in RULES),
            'Binary or sensitive pattern detected. Inspect Git locally.')


def screen_git():
    pair.cli.privacy_check()
    pending = git('ls-files', '--stage', '-z').split(b'\x00')
    objects = set()
    tracked = 0
    for row in filter(None, pending):
        attrs, name = row.split(b'\t', 1)
        mode, oid, stage = attrs.split()
        require(stage == b'0' and mode in (b'100644', b'100755'), 'Resolve index or link before review.')
        name = name.decode()
        screen_name(name)
        file = ROOT / name
        require(file.is_file() and not file.is_symlink() and file.resolve().is_relative_to(ROOT),
                'Unexpected working path.')
        work = file.read_bytes()
        screen(work)
        require(git('cat-file', 'blob', oid.decode()) == work,
                'Tracked edits differ from the index. Review changes before staging.')
        objects.add(oid)
        tracked += 1
    commits = git('rev-list', 'HEAD').splitlines()
    require(commits and tracked and git('rev-parse', '--is-shallow-repository').strip() == b'false',
            'Full branch history is required for this history check.')
    for revision in commits:
        for entry in filter(None, git('ls-tree', '-r', '-z', revision.decode()).split(b'\x00')):
            meta, path = entry.split(b'\t', 1)
            mode, kind, oid = meta.split()
            require(kind == b'blob' and mode in (b'100644', b'100755'), 'Unscreened history entry.')
            screen_name(path.decode())
            if oid not in objects:
                screen(git('cat-file', 'blob', oid.decode()))
                objects.add(oid)
    return dict(tracked_files=tracked, branch_commits=len(commits), distinct_blobs=len(objects),
                parent_commit=commits[0].decode(), checked_index=git('write-tree').decode().strip())


def match_report(saved, current, injection, run):
    require(saved['status'] == 'complete' and saved['human_attestation'] == 'not_issued'
            and saved['new_model_calls'] == 0 and saved['experiment_sha256'] == current['pair_sha256']
            and saved['comparison_file'] == current['pair_file'] and saved['score_file'] == current['score_file']
            and saved['comparison_commit'] == run['commit'] and saved['checks'] == injection
            and saved['views'] == current['views'] and saved['summary'] == current['summary']
            and saved['quoted'] == current['quoted'] and current['same_single_model']
            and [saved['model']] == current['models']['direct']
            and 'mock' not in saved['model'].lower(), 'Saved claims did not replay.')
    require(saved['target'] in current['records'] and saved['target']['case_id'] == injection['case']
            and saved['texts'] == {k:current['turns'][k] for k in ('E-P01-Q2', 'E-P05-Q2')},
            'Quoted text or case details differ.')


def check_table(text, current):
    rows = [line for line in text.splitlines() if line.startswith('| ')]
    for k, label in [('frozen_v2', 'Frozen v2'), ('original_draft', 'Original draft'),
                     ('unchanged_verdicts', 'Cases with unchanged verdicts')]:
        v = current['views'][k]
        expected = f"| {label} | {v['direct']}/{v['total']} | {v['validator']}/{v['total']} |"
        require(sum(row.startswith('| ' + label + ' |') for row in rows) == 1
                and any(row.startswith(expected) for row in rows), 'Statement table differs from replay.')
    require(current['quoted'] == 4 and all(a['quote'] == 4 for a in current['summary'].values())
            and current['changed_verdicts'] == ['T05'], 'Review the quotation counts and T05 claim.')


def check_disagreement(records):
    differences = [r for r in records if r['direct']['verdict'] != r['validator']['verdict']]
    require([r['case_id'] for r in differences] == ['T05'],
            'Check which cases differ between methods.')
    row = differences[0]
    require(row['direct']['citation'] == row['validator']['citation'] == 'wrong_participant'
            and row['direct']['verdict'] == row['original'] == 'contradicted'
            and row['validator']['verdict'] == row['frozen'] == 'insufficient_evidence',
            'The attribution or verdict does not match the T05 account.')


def check_evidence():
    p, s = review_pair.paths(honest.LOG)
    current = review_pair.audit_pair(p, s)
    check_table((ROOT / 'VERIFIED_DATA.md').read_text(encoding='utf-8'), current)
    check_disagreement(current['records'])
    run = pair.parse(p.read_bytes())
    data = pair.inputs()
    transcript = honest.capture(honest.LOG.read_text(encoding='utf-8'), p, s, current)
    injection = honest.inject(run, data)
    require(injection['simulated_verdict'] == 'supported'
            and injection['simulated_citation'] == 'wrong_participant',
            'The recorded limitation changed. Review the new behavior.')
    candidates = []
    for file in (ROOT / 'reports').glob('honest-*.json'):
        require(not file.is_symlink(), 'Unexpected report link.')
        obj = pair.parse(file.read_bytes())
        if obj.get('status') == 'complete' and obj.get('comparison_file') == p.name:
            candidates.append((file, obj))
    require(candidates, 'No completed honest run for this pair.')
    sources = [p, s, honest.LOG]
    tracked = set(git('ls-files', '-z').decode().split('\x00'))
    for file, saved in sorted(candidates):
        match_report(saved, current, injection, run)
        require(saved['n_answers'] == len(data['answers']), 'Answer count mismatch.')
        paths = [k for k in saved['sha256'] if re.fullmatch(r'reports/honest-\d{8}T\d{12}Z\.md', k)]
        require(len(paths) == 1, 'Missing linked English report.')
        md = ROOT / paths[0]
        for name, digest in saved['sha256'].items():
            require(name in tracked and pair.sha((ROOT / name).read_bytes()) == digest,
                    'A recorded report or source hash differs.')
        report = md.read_text(encoding='utf-8')
        require(transcript in report and 'simulation' in report and 'wrong_participant' in report,
                'The terminal capture or simulation disclosure is missing.')
        sources.extend([file, md])
    require(all(f.relative_to(ROOT).as_posix() in tracked for f in sources),
            'Untracked evidence. Review before including it.')
    return dict(views=current['views'], summary=current['summary'], quoted=current['quoted'],
                pair_sha256=current['pair_sha256'], comparison_commit=run['commit'],
                simulated_only=injection, checked_reports=len(candidates)), sources


def run():
    command = 'python3 -m scripts.evidence_gate'
    files = [Path(__file__), Path(honest.__file__), Path(review_pair.__file__),
             Path(pair.__file__), Path(honest.score_pair.__file__), ROOT / 'VERIFIED_DATA.md']
    audit = dict(privacy='not_run', consistency='not_run', human_signature='not_checked',
                 model_calls=0)
    lines = []
    stage = 'privacy'
    try:
        require(len(sys.argv) == 1, 'Use the documented command without arguments.')
        audit['screen'] = screen_git()
        audit[stage] = 'passed'
        lines.append('PASS | privacy patterns | index, tracked files and HEAD history')
        stage = 'consistency'
        result, sources = check_evidence()
        files.extend(sources)
        audit.update(status='checked', consistency='passed', evidence=result)
        lines.extend(['PASS | honesty checks | replay, scores, source links and simulated faults',
                      'LIMIT | a complete response can still misread the speaker',
                      'Human review and signature are separate. No signature issued.'])
    except (ValueError, OSError, KeyError, TypeError, AttributeError, IndexError,
            subprocess.SubprocessError, RecursionError) as exc:
        audit.update(status='stopped')
        audit[stage] = 'failed'
        reason = str(exc) if isinstance(exc, Stop) else 'Inspect the local checkout and original reports.'
        lines += [f'STOP | {stage} | {reason}', 'Do not sign or publish this version.']
        files = [Path(__file__)]
    record_run('gate', command, 'Pre-publication evidence checks', files, audit, lines, include_pilot=False)
    return int(audit['status'] == 'stopped')


if __name__ == '__main__':
    sys.exit(run())
