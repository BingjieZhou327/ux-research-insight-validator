"""Suggest passages for review without promoting word overlap to support."""
from collections import Counter
import math
import re
from scripts.insight_rules import names

IGNORE = frozenset("""
a an the this that these those one some all several many most everyone each every other both they their its our his her my us we you them it me i to of on by and with for at than be have had has after before is are was were do does did from as can could might would will if when how what why about
said stated reported participants users user participant interviewees people respondents customer customers need needs want wants like likes prefer prefers think thinks only dont not no use using
""".split())


def terms(text):
    text = text.casefold()
    tokens = {word[:-1] if word.endswith('s') and len(word)>4 and not word.endswith('ss') else word
              for word in re.findall(r'[a-zÀ-ž0-9]+',text)
              if 1 < len(word) <= 64 and word not in IGNORE}
    for block in re.findall(r'[\u3400-\u9fff]+',text):
        tokens.update(block[i:i+2] for i in range(len(block)-1))
    return tokens


class Finder:
    def __init__(self,index):
        self.tokens = {sid:terms(item['text']) for sid,item in index.items()}
        self.counts = Counter(word for tokens in self.tokens.values() for word in tokens)
        self.speakers = {item['participant_id'].casefold() for item in index.values()}

    def suggest(self, finding):
        target = terms(finding)-self.speakers
        rows = []
        for sid,tokens in self.tokens.items():
            shared = target & tokens
            if shared:
                score = sum(1+math.log((1+len(self.tokens))/(1+self.counts[w])) for w in sorted(shared))
                rows.append((score/math.sqrt(4+len(tokens)),sid,sorted(shared)))
        rows.sort(key=lambda item:-item[0])
        return [{'source_id':sid,'shared':shared[:6]} for _,sid,shared in rows[:5]]


def generalize(row,index, finder):
    row['related'] = finder.suggest(row['finding'])
    if re.search(r'["“].+?["”]',row['finding']) and not row['citations']:
        row['notes'].append('Quoted text has no verified attribution. Check the speaker and add a quotation in Edit study.')
        row['citation']='unattributed'
    for v in row['views']:
        if v['basis']=='wording cue':
            v['risk']='The proposed experience may overlook a requirement in this answer.'
            v['test']='Ask '+v['participant_id']+' how they would complete the task if this condition were missing.'
    seen = {v['source_id'] for v in row['views']}
    named = names(row['finding'], row['speakers'])
    # Keep exceptions and qualifications even when a condition is outside the pilot vocabulary.
    related={s['source_id'] for s in row['related']}
    for sid,item in index.items():
        if sid in seen or (row['scope']=='specific' and named and item['participant_id'] not in named):
            continue
        dissent = sid in row['counter'] and row['scope'] in ('all','most')
        condition = re.search(r'\bonly if\b|\bunless\b|\bas long as\b|只有|除非|前提是',item['text'],re.I)
        if not dissent and not (sid in related and condition):
            continue
        row['views'].append(dict(source_id=sid,participant_id=item['participant_id'],quote=item['text'],
                                 view='Exception to the group claim' if dissent else 'Condition to check',
                                 basis='wording cue',feature='unknown',topic=None,
                                 risk='A single default could exclude this participant.',
                                 test='Try the same task with an alternative that preserves this person’s choice.'))
    # Link long answers instead of duplicating them for every topic and finding.
    for v in row['views']:
        if v['basis']=='wording cue' and len(v['quote'])>500:
            v['quote']=None
    return row
