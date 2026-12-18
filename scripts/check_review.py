"""Check one proposed reference version offline, without scoring or freezing."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from scripts.pilot import ROOT, record_run

BASE = ROOT / 'data/evaluation'
PINS = {
    'inputs/test_cases.json': '6dc176d9c533edb0e887a76e923f97f0e9df48fb20a3d0793e6e3ed1adfec078',
    'inputs/transcripts.json': '9db5e619c9b2a89f108ecbc15a24c9dd6bbe9426a5b4cd2f40085e3f416be56c',
    'reference/ground_truth.json': 'e6d2546ed1b0cffd5a7bd83f4ec9cc689b1278b400ec3e786cce73a0e7d55cb5',
    'reference/revisions.json': '29f14920aa3f13254af45512dfcba4427c6d9170072dc289d241d117e9a1ef5b',
    'README.md': '60c12b94ddcb6956c0aeb0a780362ee861ff5e57f4b2a2e1fb4814666ab16aa3',
}


def require(ok):
    if not ok:
        raise ValueError('Review consistency check failed')


def index(rows, key):
    found = {row[key]: row for row in rows}
    require(found and len(found) == len(rows))
    return found


def assemble(cases, transcripts, draft, revision):
    """Build a separate candidate in memory. Keep the source draft intact."""
    require(len({d['dataset_id'] for d in (cases, transcripts, draft, revision)}) == 1)
    require(transcripts['data_type'] == 'synthetic' and revision['status'] == 'candidate')
    people = index(transcripts['participants'], 'participant_id')
    sources = index([t for p in people.values() for t in p['turns']], 'source_id')
    inputs = index(cases['cases'], 'case_id')
    original = index(draft['labels'], 'case_id')
    edits = index(revision['proposals'], 'case_id')
    keep = revision['accepted_without_revision']
    require(len(set(keep)) == len(keep) and not set(keep).intersection(edits))
    require(set(keep).union(edits) == inputs.keys() == original.keys())
    labels = []
    for key, old in original.items():
        update = edits[key]['changes'] if key in edits else {}
        require(set(update) <= {'expected_verdict', 'expected_citation_status', 'rationale',
                                'expected_evidence', 'additional_relevant_source_ids'})
        if key in edits:
            require({'expected_verdict', 'expected_citation_status'} <= update.keys())
        row = {**old, **update, 'label_status': 'candidate'}
        require(row['expected_verdict'] in {'supported', 'contradicted', 'insufficient_evidence'})
        status = row['expected_citation_status']
        require(status in {'not_applicable', 'wrong_participant', 'not_found', 'exact_match'})
        require((status != 'not_applicable') == bool(inputs[key]['claimed_citations']))
        linked = row['expected_evidence'] + row['expected_omitted_perspectives']
        require(all(e['source_id'] in sources for e in linked))
        require(set(row['additional_relevant_source_ids']) <= sources.keys())
        labels.append(row)
    counts = dict(participants=len(people), answers=len(sources), cases=len(inputs),
                  retained=len(keep), proposed=len(edits))
    return labels, counts


def check(base=BASE):
    require(not base.is_symlink() and not base.parent.is_symlink())
    for folder in ('inputs', 'reference'):
        path = base / folder
        require(not path.is_symlink() and {p.name for p in path.iterdir()} ==
                {Path(k).name for k in PINS if k.startswith(folder + '/')})
    objects = {}
    for key, expected in PINS.items():
        file = base / key
        require(file.is_file() and not file.is_symlink())
        raw = file.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == expected)
        if key.endswith('.json'):
            objects[file.name] = json.loads(raw)
    _, counts = assemble(objects['test_cases.json'], objects['transcripts.json'],
                         objects['ground_truth.json'], objects['revisions.json'])
    digest = hashlib.sha256(json.dumps(PINS, sort_keys=True).encode()).hexdigest()
    return counts, digest


def main():
    command = 'python3 -m scripts.check_review'
    try:
        require(not sys.argv[1:])
        files = subprocess.check_output(
            ['git', 'ls-files', '--', 'data/private', ':(glob)**/tonightly-review-*.json'],
            cwd=ROOT, stderr=subprocess.DEVNULL)
        require(not files)
        counts, digest = check()
        audit = dict(status='candidate_checked', counts=counts, candidate_sha256=digest,
                     files=PINS, model_called=False, scored=False)
        lines = ['Candidate v2 | hashes and links checked',
                 'Synthetic data: {participants} participants | {answers} answers | {cases} cases'.format(**counts),
                 'Review: {retained} retained | {proposed} proposed revisions'.format(**counts),
                 'Candidate SHA256: ' + digest,
                 'No freeze, model call, score or attestation.']
    except (ValueError, KeyError, OSError, TypeError, subprocess.CalledProcessError):
        audit = dict(status='stopped')
        lines = ['STOP: Check candidate files, private file tracking and command arguments.',
                 'No evaluation performed.']
    record_run('candidate', command, 'Reference candidate check', [Path(__file__)],
               audit, lines, include_pilot=False)
    return int(audit['status'] == 'stopped')


if __name__ == '__main__':
    sys.exit(main())
