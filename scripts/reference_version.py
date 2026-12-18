"""Offline version control for the reviewed synthetic benchmark. No inference."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from scripts import check_review as review
from scripts.pilot import ROOT, record_run

CANDIDATE = 'f60fc1cd1c81f8bcd1ea89bc9f69f13d3b6abf5a5b9c37504c4bab7b7ac0b066'
MERGED = '98a5ea1d38cbfb9432a0b1c92bd258e3c885384409f0bb598372e015d8a6944a'
LOCK = 'frozen-v2.json'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def resolve(base):
    """Reconstruct the scoring rows only inside the offline reference process."""
    counts, digest = review.check(base)
    if digest != CANDIDATE:
        raise ValueError('Different candidate')
    docs = []
    for name in ('inputs/test_cases.json', 'inputs/transcripts.json',
                 'reference/ground_truth.json', 'reference/revisions.json'):
        raw = (base / name).read_bytes()
        if sha(raw) != review.PINS[name]:
            raise ValueError('Files changed during review')
        docs.append(json.loads(raw))
    rows, totals = review.assemble(*docs)
    rows = [{**row, 'label_status': 'frozen_v2'} for row in rows]
    raw = json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()
    if sha(raw) != MERGED or totals != counts:
        raise ValueError('Reference assembly mismatch')
    return rows, counts


def manifest(counts):
    data = dict(schema='tonightly.reference_lock.v2', candidate_sha256=CANDIDATE,
                merged_labels_sha256=MERGED, files=review.PINS, counts=counts,
                scope='Synthetic interviews, student review with AI suggestions',
                version='v2')
    return (json.dumps(data, sort_keys=True, indent=2) + '\n').encode()


def verify(base=review.BASE):
    """For the offline scorer only. A missing or altered lock blocks scoring."""
    rows, counts = resolve(base)
    path = base / LOCK
    if path.is_symlink() or not path.is_file() or path.read_bytes() != manifest(counts):
        raise ValueError('No matching reference lock')
    return rows, counts


def freeze(base, approved_digest):
    if approved_digest != CANDIDATE:
        raise ValueError('Approval does not identify this candidate')
    _, counts = resolve(base)
    path = base / LOCK
    if path.is_symlink():
        raise ValueError('Unexpected lock path')
    if not path.exists():
        with path.open('xb') as out:
            out.write(manifest(counts))
    return verify(base)[1]


def run(args):
    opts = argparse.ArgumentParser(description=__doc__)
    mode = opts.add_mutually_exclusive_group(required=True)
    mode.add_argument('--preview', action='store_true')
    mode.add_argument('--verify', action='store_true')
    mode.add_argument('--freeze', metavar='APPROVED_CANDIDATE_SHA256')
    options = opts.parse_args(args)
    command = 'python3 -m scripts.reference_version '
    command += ('--preview' if options.preview else '--verify' if options.verify
                else '--freeze ' + (CANDIDATE if options.freeze == CANDIDATE else '[redacted]'))
    files = [Path(__file__), Path(review.__file__)]
    audit = dict(model_called=False, scored=False)
    try:
        tracked = subprocess.check_output(
            ['git', 'ls-files', '--', 'data/private', ':(glob)**/tonightly-review-*.json',
             ':(glob)**/.env', ':(glob)**/*.key', ':(glob)**/*.pem'],
            cwd=ROOT, stderr=subprocess.DEVNULL)
        if tracked:
            raise ValueError('Tracked private material')
        if options.preview:
            _, counts = resolve(review.BASE)
            status = 'preview'
        elif options.verify:
            _, counts = verify()
            status = 'verified'
        else:
            counts = freeze(review.BASE, options.freeze)
            status = 'frozen'
        audit.update(status=status, counts=counts, candidate_sha256=CANDIDATE,
                     merged_labels_sha256=MERGED)
        if not options.preview:
            files.append(review.BASE / LOCK)
            audit['manifest_sha256'] = sha(manifest(counts))
        lines = [f'Reference v2 | {status} | {counts["cases"]} cases',
                 f'{counts["retained"]} retained | {counts["proposed"]} revisions',
                 'Candidate SHA256: ' + CANDIDATE,
                 'No model call, score or attestation.']
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError):
        audit['status'] = 'stopped'
        lines = ['STOP: Check version digest, source files, lock and private file tracking.',
                 'Do not overwrite a mismatched lock or score the results.']
    record_run('version', command, 'Reference version control', files, audit,
               lines, include_pilot=False)
    return int(audit['status'] == 'stopped')


if __name__ == '__main__':
    sys.exit(run(sys.argv[1:]))
