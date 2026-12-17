"""Deterministic, source-scoped checks; never decides semantic truth."""
import json
import re
from pathlib import Path


def normalize(text):
    text = ' '.join(text.split())
    for left, right in [('"', '"'), ('“', '”')]:
        if text.startswith(left) and text.endswith(right) and len(text) >= 2:
            text = text[1:-1].strip()
            break
    return text


def build_index(dataset):
    index = {}
    seen = set()
    for participant in dataset['participants']:
        pid = participant['participant_id']
        if not isinstance(pid, str) or not pid or pid in seen:
            raise ValueError('Invalid or duplicate participant ID')
        seen.add(pid)
        for turn in participant['turns']:
            sid, text = turn['source_id'], turn['text']
            if not isinstance(sid, str) or not sid or sid in index:
                raise ValueError('Invalid or duplicate source ID')
            if not isinstance(text, str) or not normalize(text):
                raise ValueError('Empty or invalid source text')
            index[sid] = {'participant_id': pid, 'text': text}
    return index


def check_citation(index, participant_id, quote):
    if participant_id not in {v['participant_id'] for v in index.values()}:
        raise ValueError('Unknown participant ID')
    needle = normalize(quote)
    if not needle:
        raise ValueError('Empty quote')
    # Match complete contiguous wording, including punctuation; not semantic similarity.
    pattern = re.compile(r'(?<!\w)' + re.escape(needle) + r'(?!\w)')
    matches = [sid for sid, row in index.items() if pattern.search(normalize(row['text']))]
    own = [sid for sid in matches if index[sid]['participant_id'] == participant_id]
    status = 'exact_match' if own else 'wrong_participant' if matches else 'not_found'
    return {'status': status, 'matching_source_ids': matches, 'claimed_participant_matches': own}


def check_generated_evidence(index, evidence):
    """Check source ID, attributed participant and exact quote together."""
    sid, pid, quote = (evidence[k] for k in ('source_id', 'participant_id', 'quote'))
    if sid not in index:
        return {'valid': False, 'reason': 'unknown_source_id'}
    if index[sid]['participant_id'] != pid:
        return {'valid': False, 'reason': 'participant_source_mismatch'}
    needle = normalize(quote)
    if not needle or not re.search(r'(?<!\w)' + re.escape(needle) + r'(?!\w)', normalize(index[sid]['text'])):
        return {'valid': False, 'reason': 'quote_source_mismatch'}
    return {'valid': True, 'reason': 'exact_source_match'}


def main():
    root = Path(__file__).resolve().parent
    index = build_index(json.loads((root / 'data/development/transcripts.json').read_text()))
    demos = [
        ('valid quote', 'P01', 'I want personalized event recommendations.'),
        ('wrong participant', 'P02', 'I want personalized event recommendations.'),
        ('missing quote', 'P03', 'I love personalized recommendations.'),
    ]
    for title, pid, quote in demos:
        print(title + ': ' + json.dumps(check_citation(index, pid, quote)))
    print('generated evidence: ' + json.dumps(check_generated_evidence(index, {'source_id':'D-P03-Q1','participant_id':'P01','quote':'I want personalized event recommendations.'})))
    print('No LLM called; no semantic verdict or evaluation score produced.')


if __name__ == '__main__':
    main()
