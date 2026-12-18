"""Evidence checks for one supplied study. No file, model or reference access."""
import json
import re

from citation_checker import check_citation, check_generated_evidence, normalize
from scripts.full_scan import scan, unique_keys
from scripts.semantic_probe import Stop, require

# These screen common contact and credential formats. They cannot establish consent.
RISK = re.compile(r'(?i)(?:(?<![\w.+-])[\w.+-]+@[\w.-]+\.[a-z]{2,}|\b(?:sk-|gh[pousr]_|github_pat_)'
                  r'[\w-]{14,}|\b(?:api[ _-]?key|password|secret|access_token)\s*[:=]|'
                  r'\b\d{3}[- .]\d{3}[- .]\d{4}\b|/Users/[^/]+/|/home/[^/]+/|'
                  r'-----BEGIN [A-Z ]*PRIVATE KEY-----|\bBearer\s+[\w.~-]{10,})')
ID = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,47}')
STATUSES = ('supported', 'insufficient_evidence', 'contradicted', 'mixed')
CITATIONS = ('exact_match', 'not_found', 'wrong_participant', 'not_applicable', 'wrong_source')


def parse(raw):
    def invalid(_):
        raise Stop('JSON numbers must be finite.')
    try:
        return json.loads(raw, object_pairs_hook=unique_keys, parse_constant=invalid)
    except (ValueError, TypeError, RecursionError):
        raise Stop('Use valid JSON without duplicate fields.') from None


def exact(obj, fields, optional=()):
    require(isinstance(obj, dict) and set(fields) <= obj.keys() <= set(fields) | set(optional),
            'An input object has missing or unexpected fields. Use the example format.')


def string(value, limit=2400):
    require(isinstance(value, str) and value.strip() and len(value) <= limit and
            not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff]', value),
            'Missing, empty, too long or invalid text.')
    require(not RISK.search(value), 'Possible personal information or credential. Remove identifying details before continuing.')
    return value.strip()


def ident(value):
    require(isinstance(value, str) and ID.fullmatch(value), 'Use short letters, digits, dots, dashes or underscores for IDs.')
    require(not RISK.search(value), "Possible private identifier.")
    return value


def clean(data):
    exact(data, ('data_type', 'answers', 'cases'), ('title', 'design', 'extraction'))
    require(data['data_type'] in ('synthetic','deidentified'), 'Use fictional or authorized de-identified interviews.')
    for k, cap in [('answers', 200), ('cases', 40)]:
        require(isinstance(data[k], list) and 1 <= len(data[k]) <= cap,
                f'Provide 1 to {cap} entries for {k}.')
    require(len(data['answers']) * len(data['cases']) <= 2000, 'Split this study into fewer findings per audit.')
    out = dict(data_type=data['data_type'], title=string(data.get('title', 'Untitled study'), 120),
               answers=[], cases=[], design={})
    if 'extraction' in data:
        require(data['extraction'] in ('rules','claude') and
                (data['data_type']=='synthetic' or data['extraction']=='rules'), 'Invalid extraction method.')
        out['extraction']=data['extraction']
    ids, people, keys = set(), set(), set()
    for a in data['answers']:
        exact(a, ('participant_id', 'source_id', 'text'), ('question','origin'))
        sid, pid = ident(a['source_id']), ident(a['participant_id'])
        require(sid.lower() not in ids, 'Duplicate source ID. Each answer needs a unique ID.')
        ids.add(sid.lower())
        people.add(pid)
        text = string(a['text'],12000)
        require(normalize(text), 'The answer has no words.')
        out['answers'].append(dict(source_id=sid, participant_id=pid, text=text,
                                   question=string(a.get('question', 'Interview'), 500)))
        if 'origin' in a:
            out['answers'][-1]['origin']=string(a['origin'],120)
    require(len({p.lower() for p in people}) == len(people), 'Ambiguous participant IDs.')
    for c in data['cases']:
        exact(c, ('case_id', 'finding'), ('claimed_citations','origin','report_text'))
        cid = ident(c['case_id'])
        require(cid.lower() not in keys, 'Duplicate finding ID.')
        keys.add(cid.lower())
        cites = c.get('claimed_citations', [])
        require(isinstance(cites, list) and len(cites) <= 20, 'Use up to 20 citations per finding.')
        checked = []
        for q in cites:
            exact(q, ('participant_id', 'quote'), ('source_id',))
            pid = ident(q['participant_id'])
            require(pid in people, 'Verify the quoted speaker on '+cid+'. The ID must match the participant list.')
            txt = string(q['quote'])
            require(normalize(txt), 'An empty quotation cannot be checked.')
            claim = dict(participant_id=pid, quote=txt)
            if 'source_id' in q:
                claim['source_id'] = ident(q['source_id'])
            checked.append(claim)
        out['cases'].append(dict(case_id=cid, finding=string(c['finding'], 1200), claimed_citations=checked))
        for key,cap in (('origin',120),('report_text',12000)):
            if key in c:
                out['cases'][-1][key] = string(c[key],cap)
    design = data.get('design', {})
    require(isinstance(design, dict) and set(design) <= TOPICS.keys() and
            all(v in ('included', 'missing', 'unknown') for v in design.values()),
            'Unknown design topic or status.')
    out['design'] = dict(design)
    return out


# A small, inspectable English vocabulary. No case or participant IDs in these rules.
# The last two fields are hypotheses and prototype tasks, never measured impact.
TOPICS = {
    'schedule': ('Schedule fit', r'\b(?:schedule|calendar|event date|start time|timing|time conflict|availability)\b',
                 'An inconvenient date may surface too late.', 'Ask someone to find an event that fits their calendar.'),
    'transit': ('Public transit', r'\b(?:transit|train|bus|subway|metro|public transport(?:ation)?)\b',
                'Someone without a car may choose an unreachable venue.', 'Find a route to the venue without driving.'),
    'access': ('Venue accessibility', r'\b(?:accessib\w+|step[ -]free|wheelchair|ramp|elevator)\b',
               'A visitor may be unable to verify access before booking.', 'Find out whether a step-free entrance is available.'),
    'privacy': ('Privacy controls', r'\b(?:privacy|personal data|delete (?:my |their )?\w* ?history|data sharing)\b',
                'A person may decline personalization without control of their data.', 'Change data permissions before enabling recommendations.'),
    'location': ('Location sharing', r'\b(?:location|geolocation|neighbou?rhood|gps)\b',
                 'A mandatory location prompt may block discovery.', 'Try finding events without sharing a precise location.'),
    'browse': ('Independent browsing', r'\b(?:brows\w*|explore on my own|look through all)\b',
               'A recommendation-only feed may hide other events.', 'Look for an event outside the suggested list.'),
    'price': ('Price and fees', r'\b(?:costs?|budget\w*|pric\w*|fees?|afford\w*|cheap\w*)\b',
              'An unexpected fee may change the decision.', 'Check the total including fees before booking.'),
    'alerts': ('Notification choice', r'\b(?:notif\w*|alerts?|reminders?|texts?|sms)\b',
               'Unwanted reminders may lead people to opt out.', 'Choose the timing or switch reminders off.'),
    'optout': ('Opt-in and opt-out', r'\b(?:opt[ -](?:in|out)|turn (?:them |it )?off|disable|unsubscribe)\b',
               'A permanent choice may discourage a trial.', 'Enable the feature and then undo that choice.'),
    'personal': ('Personalization', r'\b(?:personali[sz]\w*|recommend\w*|suggestions?|tailored)\b',
                 'A default based on assumed interest may exclude other preferences.', 'Compare starting with suggestions and starting with a full list.'),
    'language': ('Language choice', r'\b(?:language|translat\w*|subtitles?|captions?)\b',
                 'A reader may miss essential details.', 'Locate content in a preferred language.'),
    'offline': ('Offline access', r'\b(?:offline|without (?:wifi|internet)|no signal)\b',
                'Someone may lose access on an unreliable connection.', 'Try the task after disconnecting.'),
}
UNIVERSAL = r'\b(?:everyone|everybody|all (?:\w+ )?(?:users?|people|interviewees|participants|respondents|customers)|every (?:user|participant|respondent|person|interviewee|customer)|unanimous\w*)\b'
MOST = r'\b(?:most (?:users|people|participants|respondents|customers)|(?:the |a )?majority of)\b'
ONLY = r'\b(?:only (?:priorities|criteria|factors|considerations|things|needs|requirements)|nothing else|sole (?:factor|priority|criterion)|care only about|only care about)\b'
CONDITION = r'只有|除非|前提是|\b(?:only if|if i (?:could|can)|provided that|unless|as long as|on condition that)\b'


def topics(text):
    return {k for k, (_, pattern, _, _) in TOPICS.items() if re.search(pattern, text, re.I)}


def scope(finding):
    f = re.sub(r'["“].+?["”]', '', finding.lower())
    if re.search(ONLY, f):
        return 'exclusive'
    if re.search(r'\bnot (?:all|every\w*)\b', f):
        return 'specific'
    if re.match(r'(?:所有|每位|每个|全部)(?:用户|受访者|参与者)',f):
        return 'all'
    if re.match(r'(?:多数|大多数|超过一半的)(?:用户|受访者|参与者)',f):
        return 'most'
    if re.search(UNIVERSAL, f):
        return 'all'
    return 'most' if re.search(MOST, f) else 'specific'


def cited(index, q):
    match = check_citation(index, q['participant_id'], q['quote'])
    sid = q.get('source_id')
    if sid:
        ok = check_generated_evidence(index, q)
        match['link_check'] = ok['reason']
        if not ok['valid'] and match['status'] == 'exact_match':
            match['status'] = 'wrong_source'
    owners = [sid] if sid and match['status'] == 'exact_match' else match['claimed_participant_matches']
    # An exact substring can still reverse a speaker's meaning when clipped.
    negation = r"\b(?:no|not|never|don’t|don't|wouldn't|wouldn’t|cannot|can't|can’t|dislike|avoid|refuse|reject)\b"
    polarity_ids = []
    needle = normalize(q['quote'])
    for s in owners:
        sentences = re.split(r'(?<=[.!?])\s+', normalize(index[s]['text']))
        if not re.search(negation, needle, re.I) and any(
                needle in line and re.search(negation, line, re.I) for line in sentences):
            polarity_ids.append(s)
    cut = [s for s in owners if re.search(CONDITION, index[s]['text'], re.I)
           and not re.search(CONDITION, q['quote'], re.I)]
    return dict(**q, **match, omitted_condition_ids=cut, check_negation_ids=polarity_ids)


def names(finding, people):
    plain = re.sub(r'["“].+?["”]', '', finding)
    return {p for p in people if re.search(r'(?<![a-z0-9_])'+re.escape(p)+r'(?![a-z0-9_])', plain, re.I)}


ATTRIBUTION = re.compile(
    r'\s*([a-zA-Z0-9_.-]+)(?:\s+(?:said|stated|wrote|reported)\s*[:,]?|'
    r'\s*(?:说|表示|提到)\s*[：:，,]?)\s*["“](.+?)["”][.!。！]?\s*', re.I)


def quote_claim(c):
    return bool(ATTRIBUTION.fullmatch(c['finding']))


def verbatim_ids(c, index):
    if not quote_claim(c):
        return set()
    pid, text = ATTRIBUTION.fullmatch(c['finding']).groups()
    if pid not in {t['participant_id'] for t in index.values()}:
        return set()
    return set(check_citation(index, pid, text)['claimed_participant_matches'])


def opposing_terms(f, t):
    """A small set of explicit incompatible choices, never an inference from silence."""
    for topic, requested, limited in (
        ('alerts', r'\b(?:daily|every day)\b', r'\bonly (?:want |accept |receive )?(?:weekend|weekly|monthly)\b'),
        ('alerts', r'\b(?:want|receive|send) (?:me )?(?:notifications|alerts|reminders)\b',
         r'\b(?:i never want|do not send me|i refuse all) (?:notifications|alerts|reminders)\b'),
        ('location', r'\b(?:share|sharing) (?:my |their )?(?:precise|exact) location\b',
         r'\b(?:never share|do not share|not) (?:my |their )?(?:precise|exact) location\b'),
    ):
        if topic in topics(f) & topics(t) and re.search(requested, f) and re.search(limited, t):
            if not re.search(r"\b(?:don't|not|no|avoid|never|only if|unless)\b", f):
                return True
    return False


def personal_relation(claim, answer, pid):
    """Compare a short named preference, keeping its conditions and negation."""
    start=pid.lower()+' '
    f=normalize(claim).lower().rstrip('.!?')
    t=normalize(answer).lower().rstrip('.!?')
    cn = re.fullmatch(re.escape(pid.lower())+r'\s*(不|没)?(需要|希望|想要|喜欢|想|使用|愿意)(.+?)[。！？]?', f)
    reply = re.fullmatch(r'我(不|没)?(需要|希望|想要|喜欢|想|使用|愿意)(.+?)[。！？]?',t)
    if cn and reply and cn.groups()[1:]==reply.groups()[1:] and not re.search('不|没|如果|除非|只有',cn[3]):
        return 'support' if cn[1]==reply[1] else 'counter'
    if not f.startswith(start) or not t.startswith('i '):
        return None
    rest=f[len(start):]
    if re.search(r'\b(?:they|someone|other|others|people|friends|users|participants)\b',rest):
        return None
    rest=re.sub(r'\btheir\b','my',rest)
    def polarity(text):
        m=re.fullmatch(r"(?:(do not |does not |don['’]t |doesn['’]t |never ))?(want|need|like|prefer|use|require|support|request|accept|expect)s? (.+)",text)
        if not m or re.search(r'\b(?:never|no|unless|except|not)\b',m[3]):
            return None
        return (m[2],m[3]),bool(m[1])
    a,b=polarity(rest),polarity(t[2:])
    if a and b and a[0]==b[0]:
        return 'support' if a[1]==b[1] else 'counter'
    return None


def declared_group_size(finding):
    m=re.match(r'all (\d{1,6}|one|two|three|four|five|six|seven|eight|nine|ten) (?:participants|people|users|interviewees|respondents|customers)\b',finding.lower())
    if not m:
        return None
    return int(m[1]) if m[1].isdigit() else 'zero one two three four five six seven eight nine ten'.split().index(m[1])


def literal_turn(f, answer, pid):
    """Accept direct wording or one named-speaker restatement with pronouns shifted."""
    target = normalize(answer).lower().rstrip('.!?')
    original = normalize(f).lower().rstrip('.!?')
    if original == target:
        return True
    start = pid.lower()+' '
    if not original.startswith(start) or not target.startswith('i '):
        return False
    rest = original[len(start):]
    if re.search(r'\b(?:other|others|someone|people|friends|users|participants|team)\b', rest):
        return False
    # Keep all conditions and content words. Never remove a negation or a number.
    pronouns = {'they':'i','their':'my','themselves':'myself'}
    return 'i '+re.sub(r'\b(?:they|their|themselves)\b',
                        lambda m:pronouns[m[0]],rest) == target


def group_relation(claim, text):
    cn=re.fullmatch(r'(?:所有|每位|每个|全部|多数|大多数|超过一半的)(?:用户|受访者|参与者)都?(.+)',claim)
    if cn:
        return personal_relation('pid'+cn[1],text,'pid')
    """Check a narrow class of first-person declarations for group quantifiers."""
    m = re.fullmatch(r'(?:'+UNIVERSAL+'|'+MOST+r'(?: (?:the )?participants)?)\s+'
                     r'(want|like|prefer|need|use|require|support|request|expect|accept|welcome)s?\s+(.+)',
                     claim.strip().rstrip('.!?'))
    if not m:
        return None
    verb, rest = m.groups()
    rest = re.sub(r'\btheir\b', 'my', rest)
    rest = re.sub(r'\bthey\b', 'i', rest)
    if re.search(r'\b(?:not|unless|without|except|never|no|some|any)\b',rest):
        return None
    sent = normalize(text).lower().rstrip('.!?')
    if sent == 'i '+verb+' '+rest:
        return 'support'
    if sent in {'i '+neg+' '+verb+' '+rest for neg in ("do not", "don't", "don’t", "never")}:
        return 'counter'
    return None


def local(c, index, citations):
    """All turns are inspected, even after a counterexample. Deliberately narrow rules."""
    f = c['finding'].lower()
    kind, focus = scope(f), topics(f)
    people = {a['participant_id'] for a in index.values()}
    named = names(c['finding'], people)
    linked = {q['participant_id'] for q in citations}
    exact_ids = verbatim_ids(c, index)
    hints, rel = [], {}
    positive_pref = bool(re.search(r'\b(?:want|prefer|like|welcome|request)\w*\b', f)) and not re.search(
        r"\b(?:no|not|never|don't|wouldn’t|don’t|avoid|dislike|instead|rather)\b", f)
    # Limit exhaustive-list checks to the most relevant question when one is clear.
    def words(t):
        return set(re.findall(r'[a-z]{4,}', t.lower())) - {'what','would','that','which','only','with','from','they','their','about','have'}
    affinity = {q:len(words(q) & words(f)) for q in {a['question'] for a in index.values()}}
    strongest = max(affinity.values())
    for sid, a in index.items():
        pid, t, q = a['participant_id'], a['text'].lower(), a['question']
        seen, label = topics(t), 'context'
        relevant = not named or pid in named
        if relevant and quote_claim(c):
            if sid in exact_ids:
                label = 'support'
            elif opposing_terms(f, t):
                label = 'counter'
        elif relevant:
            if kind == 'exclusive' and (not strongest or affinity[q] == strongest):
                if re.search(r'\b(?:need|require|important|must|matters?|priority|depend\w* on)\b', t) and not re.search(
                        r"\b(?:not|never|don't|don’t|no)\b", t):
                    for key in sorted(seen - focus):
                        hints.append((sid, key))
                        if strongest and re.search(r'\b(?:deciding|attend|book|choos\w*|decision)\b', t+' '+q.lower()):
                            label = 'counter'
            elif kind in ('all', 'most') and 'personal' in focus and positive_pref:
                if 'personal' in seen and re.search(
                    r"\b(?:prefer .{0,60}(?:myself|instead|rather)|no strong preference (?:for|about) (?:personalized|recommendations)|(?:do not (?:want|like)|dislike|reject) (?:any |the )?(?:personalized )?(?:recommendations|suggestions))\b", t):
                    if kind == 'all':
                        label = 'counter'
                elif 'browse' in seen and re.search(r'(?:do not want an algorithm|rather than .{0,20}recommend)', t):
                    if kind == 'all':
                        label = 'counter'
                if seen & {'personal','browse'} and not ('alerts' in seen and 'alerts' not in focus and not re.search('recommend|suggest', t)):
                    for key in sorted(seen - focus - {'personal'}):
                        hints.append((sid, key))
            elif len(named) <= 1 and kind == 'specific':
                if literal_turn(f, t, pid):
                    label = 'support'
                elif named:
                    label = personal_relation(f, t, pid) or label
            if kind in ('all','most'):
                label = group_relation(f, t) or label
            if label == 'context' and (kind == 'all' or (kind == 'specific' and named)) and opposing_terms(f, t):
                label = 'counter'
            if re.search(CONDITION, t) and not re.search(CONDITION, f) and (seen & focus or pid in linked):
                for key in sorted((seen - focus) or {'condition'}):
                    hints.append((sid, key))
        rel[sid] = label
    return rel, hints


def risk(sid, key, index, design):
    label, _, impact, task = TOPICS.get(key, ('Stated condition', '', 'The proposal may omit a condition for acceptance.',
                                            'Check the stated condition before rollout.'))
    return {'source_id':sid, 'participant_id':index[sid]['participant_id'], 'topic':key,
            'view':label, 'quote':index[sid]['text'], 'risk':impact, 'test':task,
            'feature':design.get(key, 'unknown'), 'basis':'wording cue'}


def assemble(data, c, index, model=None):
    cites = [cited(index, q) for q in c['claimed_citations']]
    kind = scope(c['finding'])
    people = {t['participant_id'] for t in index.values()}
    named = names(c['finding'], people)
    qstatus = next((q['status'] for q in cites if q['status'] != 'exact_match'),
                   'exact_match' if cites else 'not_applicable')
    if quote_claim(c):
        # Preserve explicit per-finding attribution even if an edited citation cites a different person.
        speaker, phrase = ATTRIBUTION.fullmatch(c['finding']).groups()
        if speaker in people and not any(q['participant_id']==speaker and normalize(q['quote'])==normalize(phrase) for q in cites):
            cites.insert(0,cited(index,dict(participant_id=speaker,quote=phrase)))
            if cites[0]['status'] != 'exact_match' or qstatus == 'not_applicable':
                qstatus = cites[0]['status']
    rules, cues = local(c, index, cites)
    views, rejected, notes = [], [], []
    for q in cites:
        if q['check_negation_ids']:
            notes.append('A negative expression appears outside the excerpt. Read the complete answer before quoting it.')
        for s in q['omitted_condition_ids']:
            cues.append((s, 'condition'))
    if model is None:
        labels = rules
    else:
        labels = model['relations'].copy()
        for item in model['omissions']:
            result = check_generated_evidence(index, item)
            if result['valid']:
                matches = topics(item['quote']) & topics(item['view'])
                key = next(iter(matches)) if len(matches) == 1 else None
                views.append(dict(**item, basis='model suggestion',
                                  feature=data['design'].get(key, 'unknown'), topic=key))
            else:
                rejected.append(dict(reason=result['reason'], source_id=item['source_id']))
    require(labels.keys() == index.keys(), 'An answer is missing or unexpected. No verdict issued.')
    raw_support = {s for s in labels if labels[s] == 'support'}
    # Exact quote existence is directly verifiable. A wrong attribution cannot
    # supply positive evidence for the named speaker, even with complete rows.
    if quote_claim(c):
        verified = verbatim_ids(c, index)
        if raw_support - verified:
            notes.append('Removed support that did not match the named speaker and wording.')
        labels = {s:'support' if s in verified else
                  ('counter' if rules[s] == 'counter' or
                   (model and labels[s] == 'counter' and index[s]['participant_id'] in named
                    and model['citation'] != 'wrong_participant' and qstatus != 'wrong_participant')
                   else 'context') for s in index}
    elif named and kind == 'specific':
        for sid in index:
            if index[sid]['participant_id'] not in named and labels[sid] != 'context':
                labels[sid] = 'context'
                notes.append('Excluded evidence about another speaker from the personal claim.')
    if not cites and re.fullmatch(r'["“][^"”]+["”][.!。！]?', c['finding']):
        labels = {sid:'context' for sid in index}
        notes.append('The quotation lacks a speaker. Check who said it before drawing a conclusion.')
    for s, k in dict.fromkeys(cues):
        if k == 'condition' and any(ss == s and topic != 'condition' for ss, topic in cues):
            continue
        if not any(v['source_id'] == s and k == v['topic'] for v in views):
            views.append(risk(s, k, index, data['design']))
    scan_result = scan(data['answers'], index, lambda a: labels[a['source_id']])
    plus, minus = scan_result['supporting_ids'], scan_result['counter_ids']
    supporting = {index[s]['participant_id'] for s in plus}
    verdict = scan_result['status'].replace('insufficient', 'insufficient_evidence')
    threshold = {'all':len(people),'most':len(people)//2 + 1}.get(kind)
    if verdict == 'supported' and ((threshold and len(supporting) < threshold) or
                                   (kind == 'specific' and named - supporting)):
        verdict = 'insufficient_evidence'
        notes.append('The supporting answers do not cover the claimed group.')
    if kind == 'most' and minus:
        opponents = {index[s]['participant_id'] for s in minus}
        if supporting & opponents:
            verdict = 'mixed'
        elif len(supporting) >= threshold:
            verdict = 'supported'
            notes.append('A majority was identified. Preserve the dissenting answers.')
        elif len(opponents) > len(people)-threshold:
            verdict = 'contradicted'
        else:
            verdict = 'insufficient_evidence'
            notes.append('One exception alone need not disprove a majority claim.')
    if kind == 'all' and minus and plus and supporting != people:
        verdict = 'contradicted'
        notes.append('An explicit exception rules out unanimity.')
    declared = declared_group_size(c['finding'])
    if declared is not None and declared != len(people):
        notes.append('The stated number of participants differs from the supplied roster. Verify the group before use.')
        if verdict == 'supported':
            verdict = 'insufficient_evidence'
    if qstatus == 'wrong_participant':
        notes.append('The words appear under a different participant. The named speaker may hold a similar view.')
    if qstatus not in ('exact_match', 'not_applicable'):
        notes.append('Repair the citation before using it. A bad link does not imply disagreement.')
    if rejected:
        notes.append('Unmatched model excerpts were quarantined. Inspect the rejected items.')
    cited_people = {q['participant_id'] for q in cites if q['status']=='exact_match'}
    if kind in ('all','most') and len(cited_people) < threshold:
        notes.append('Missing verified citations for '+', '.join(sorted(people-cited_people))+'. Check the scope against their answers.')
    if qstatus == 'exact_match' and verdict == 'insufficient_evidence':
        notes.append('The wording checks out. The additional inference still lacks sufficient evidence.')
    if not model and verdict == 'insufficient_evidence':
        notes.append('No sufficient match under the local rules. Check paraphrases and intent in the full text.')
    if model and model['verdict'] != verdict:
        notes.append('The evidence checks changed the model verdict. Review both before use.')
    if not plus and not minus and not views:
        notes.append('Ask for a source that addresses the specific claim and its conditions.')
    if views:
        action = 'Check the highlighted answers and preserve any qualifying conditions before applying the finding.'
    elif any(q['check_negation_ids'] for q in cites):
        action = 'Check the quoted words against the full answer for a possible change in meaning.'
    elif verdict == 'supported':
        action = 'Read the matched answer in context before keeping this finding.'
    else:
        action = 'Narrow the finding to the words you can support, or ask a follow-up question.'
    if quote_claim(c) and minus:
        action = 'Read the named speaker’s conflicting statement and correct the wording before reuse.'
    elif quote_claim(c) and not plus:
        action = 'Remove the attribution or cite the named person’s own words. Their preference may still be similar.'
    return dict(case_id=c['case_id'], finding=c['finding'], verdict=verdict,
                citation=qstatus, citations=cites, scope=kind, threshold=threshold,
                speakers=sorted(people), cited=sorted(cited_people), supporting=sorted(supporting),
                support=plus, counter=minus, relations=labels, views=views, rejected=rejected,
                notes=list(dict.fromkeys(notes)), action=action, model_verdict=model['verdict'] if model else None,
                draft_edit=model.get('edit') if model else None, human_review_required=True)
