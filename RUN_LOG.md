
## 2026-12-17T15:18:17.830689+00:00 — Synthetic pilot scope probe

Command: `python3 -m scripts.scope_probe`

```text
P01 explicitly requested personalized event recommendations.
  citation=exact_match | scope=rule_not_triggered
All participants explicitly requested personalized event recommendations.
  citation=exact_match | scope=review_missing_citations
  Without verified citations: P02, P03, P04, P05
Uncited does not mean opposed. Semantic verdicts were not evaluated.
Audit: reports/scope-20261217T151817830689Z.json
```

## 2026-12-17T15:24:54.254884+00:00 — Synthetic pilot scope probe

Command: `python3 -m scripts.scope_probe`

```text
P01 explicitly requested personalized event recommendations.
  citation=exact_match | scope=rule_not_triggered
All participants explicitly requested personalized event recommendations.
  citation=exact_match | scope=review_missing_citations
  Without verified citations: P02, P03, P04, P05
Every participant explicitly requested personalized event recommendations.
  citation=exact_match | scope=review_missing_citations
  Without verified citations: P02, P03, P04, P05
Uncited does not mean opposed. Semantic verdicts were not evaluated.
Audit: reports/scope-20261217T152454254884Z.json
```

## 2026-12-17T16:02:03.757889+00:00 — Single-speaker views in synthetic pilot citations

Command: `python3 -m scripts.viewpoint_probe`

```text
AI-proposed development codes, pending human review
selective: speakers 2/5 | single-speaker excerpts 0/3
  Review P03 independent_browsing (speaker uncited)
  Review P04 privacy_condition (speaker uncited)
  Review P05 price_priority (speaker uncited)
clipped: speakers 5/5 | single-speaker excerpts 2/3
  Review P04 privacy_condition (speaker cited, excerpt missing)
restored: speakers 5/5 | single-speaker excerpts 3/3
Check the summary's meaning by hand. This probe only compares citations.
Audit: reports/viewpoints-20261217T160203757889Z.json
```

## 2026-12-17T16:15:28.665603+00:00 — Compare proposed designs against pilot excerpts

Command: `python3 -m scripts.design_probe`

```text
Synthetic pilot. Both proposals use personalized event recommendations.
clipped    A | Missing excerpt: privacy_condition | Missing feature: privacy_controls | Unknown: -
clipped    B | Missing excerpt: privacy_condition | Missing feature: - | Unknown: -
restored   A | Missing excerpt: - | Missing feature: privacy_controls | Unknown: -
restored   B | Missing excerpt: - | Missing feature: - | Unknown: -
D-P04-Q1: I'm concerned about how my personal data is used. I would only consider personalized recommendations if I could control my privacy settings.
Hypothesis if the design omits privacy controls: Someone who needs control over their data may decline personalization.
Usability task: Before using recommendations, change which personal data the app can use.
Human review required. Actual user impact is unmeasured.
Audit: reports/design-20261217T161528665603Z.json
```

## 2026-12-17T16:30:06.458111+00:00 — Integrated Tonightly pilot review

Command: `python3 -m scripts.validate --open`

```text
Tonightly | Synthetic development data | Human review required
selective  | speakers 2/5 | excerpts 0/3 | rule_not_triggered
universal  | speakers 1/5 | excerpts 0/3 | review_missing_citations
clipped    | speakers 5/5 | excerpts 2/3 | rule_not_triggered
restored   | speakers 5/5 | excerpts 3/3 | rule_not_triggered
Design A | missing: privacy_controls | unknown: -
Design B | missing: - | unknown: -
Check meaning against the interviews. Design impacts are hypotheses.
Review: reports/review-20261217T163006458111Z.html
Audit: reports/review-20261217T163006458111Z.json
```

## 2026-12-17T21:04:09.274042+00:00 — Full transcript coverage on synthetic examples

Command: `python3 -m scripts.validate --full-scan --open`

```text
Synthetic examples | Preassigned relations | No model called
no_support | 2/2 checked | insufficient
elsewhere | 2/2 checked | supported
opposed | 2/2 checked | contradicted
conflict | 3/3 checked | mixed
Review: reports/coverage-20261217T210409274042Z.html
Audit: reports/coverage-20261217T210409274042Z.json
```

## 2026-12-17T21:09:52.686621+00:00 — Synthetic evidence relation check

Command: `python3 -m scripts.semantic_probe`

```text
Development only | 4 scenarios | 9 answer occurrences
Prompt prepared locally. No model called or predictions issued.
Audit: reports/semantic-20261217T210952686621Z.json
```

## 2026-12-17T21:09:52.732230+00:00 — Synthetic evidence relation check

Command: `python3 -m scripts.semantic_probe --live`

```text
STOP: Claude CLI not found in Terminal. Check the Claude Code installation.
No findings issued. No fallback labels used.
Audit: reports/semantic-20261217T210952732230Z.json
```

## 2026-12-17T21:13:15.638492+00:00 — Synthetic evidence relation check

Command: `python3 -m scripts.semantic_probe --live`

```text
Development only | 4 scenarios | 9 answer occurrences
MODEL JUDGMENTS | cited turn only -> all turns
no_support: insufficient -> insufficient | 2/2 checked
elsewhere: insufficient -> supported | 2/2 checked
opposed: insufficient -> contradicted | 2/2 checked
conflict: insufficient -> mixed | 3/3 checked
Same model judgments, two evidence scopes. No accuracy score.
Audit: reports/semantic-20261217T211315638492Z.json
```

## 2026-12-17T21:22:31.939639+00:00 — Reference candidate check

Command: `python3 -m scripts.check_review`

```text
Candidate v2 | hashes and links checked
Synthetic data: 5 participants | 15 answers | 12 cases
Review: 10 retained | 2 proposed revisions
Candidate SHA256: f60fc1cd1c81f8bcd1ea89bc9f69f13d3b6abf5a5b9c37504c4bab7b7ac0b066
No freeze, model call, score or attestation.
Audit: reports/candidate-20261217T212231939639Z.json
```

## 2026-12-17T21:47:13.699824+00:00 — Reference version control

Command: `python3 -m scripts.reference_version --freeze f60fc1cd1c81f8bcd1ea89bc9f69f13d3b6abf5a5b9c37504c4bab7b7ac0b066`

```text
Reference v2 | frozen | 12 cases
10 retained | 2 revisions
Candidate SHA256: f60fc1cd1c81f8bcd1ea89bc9f69f13d3b6abf5a5b9c37504c4bab7b7ac0b066
No model call, score or attestation.
Audit: reports/version-20261217T214713699824Z.json
```

## 2026-12-17T21:47:13.733680+00:00 — Reference version control

Command: `python3 -m scripts.reference_version --verify`

```text
Reference v2 | verified | 12 cases
10 retained | 2 revisions
Candidate SHA256: f60fc1cd1c81f8bcd1ea89bc9f69f13d3b6abf5a5b9c37504c4bab7b7ac0b066
No model call, score or attestation.
Audit: reports/version-20261217T214713733680Z.json
```

## 2026-12-17T21:52:19.609904+00:00 — Reference version control

Command: `python3 -m scripts.reference_version --verify`

```text
Reference v2 | verified | 12 cases
10 retained | 2 revisions
Candidate SHA256: f60fc1cd1c81f8bcd1ea89bc9f69f13d3b6abf5a5b9c37504c4bab7b7ac0b066
No model call, score or attestation.
Audit: reports/version-20261217T215219609904Z.json
```

## 2026-12-17T21:52:19.726275+00:00 — Synthetic paired comparison

Command: `python3 -m scripts.paired_eval`

```text
PASS | tracked file checks and frozen input hashes
Synthetic inputs | 12 cases | 15 answers | 180 required validator relations
Preview only. No model call or predictions.
Audit: reports/pair-20261217T215219726275Z.json
```

## 2026-12-17T21:52:39.014048+00:00 — Synthetic paired comparison

Command: `python3 -m scripts.paired_eval --live`

```text
PASS | tracked file checks and frozen input hashes
Synthetic inputs | 12 cases | 15 answers | 180 required validator relations
direct | 12/12 cases | claude-sonnet-5-5
validator | 12/12 cases | claude-sonnet-5-5
Pair complete. Score separately from this audit.
Audit: reports/pair-20261217T215239014048Z.json
```

## 2026-12-17T21:52:39.062610+00:00 — Offline paired scoring

Command: `python3 -m scripts.score_pair reports/pair-20261217T215239014048Z.json`

```text
Frozen v2 | synthetic reference agreement | no new model call
direct | verdict 11/12 | quoted 4/4 | both 11/12 | mixed 0
validator | verdict 12/12 | quoted 4/4 | both 12/12 | mixed 0
verdict_gains: T05
verdict_losses: none
One paired run. Review mismatches and evidence by hand.
Audit: reports/score-20261217T215239062610Z.json
```

## 2026-12-17T21:59:44.256292+00:00 — Post-hoc reference sensitivity

Command: `python3 -m scripts.review_pair --open`

```text
Offline replay matches the saved score | no new model calls
T05 | draft contradicted -> frozen insufficient_evidence
  direct | contradicted | wrong_participant
  validator | insufficient_evidence | wrong_participant
frozen_v2 | direct 11/12 | validator 12/12
original_draft | direct 12/12 | validator 11/12
unchanged_verdicts | direct 11/11 | validator 11/11
Frozen v2 is primary. The other two rows are post-hoc checks only.
Review: reports/sensitivity-20261217T215944256292Z.html
Audit: reports/sensitivity-20261217T215944256292Z.json
```

## 2026-12-17T22:04:23.708328+00:00 — Offline break attempts and limits

Command: `python3 -m scripts.honest_run`

```text
PASS | tracked-file screening and saved score replay
PASS | missing relation blocked before verdict
PASS | edited prediction blocked before scoring
LIMIT | simulated T05 | E-P05-Q2 marked support | supported + wrong_participant
Original run unchanged. No new model calls. No human attestation.
Report: reports/honest-20261217T220423707993Z.md
Audit: reports/honest-20261217T220423708328Z.json
```

## 2026-12-18T00:27:18.428686+00:00 — Pre-publication evidence checks

Command: `python3 -m scripts.evidence_gate`

```text
PASS | privacy patterns | index, tracked files and HEAD history
PASS | honesty checks | replay, scores, source links and simulated faults
LIMIT | a complete response can still misread the speaker
Human review and signature are separate. No signature issued.
Audit: reports/gate-20261218T002718428686Z.json
```

## 2026-12-18T00:40:49.980689+00:00 — Pre-publication evidence checks

Command: `python3 -m scripts.evidence_gate`

```text
PASS | privacy patterns | index, tracked files and HEAD history
PASS | honesty checks | replay, scores, source links and simulated faults
LIMIT | a complete response can still misread the speaker
Human review and signature are separate. No signature issued.
Audit: reports/gate-20261218T004049980689Z.json
```

## 2026-12-18T00:51:56.719829+00:00 — Pre-publication evidence checks

Command: `python3 -m scripts.evidence_gate`

```text
PASS | privacy patterns | index, tracked files and HEAD history
PASS | honesty checks | replay, scores, source links and simulated faults
LIMIT | a complete response can still misread the speaker
Human review and signature are separate. No signature issued.
Audit: reports/gate-20261218T005156719829Z.json
```

## 2026-12-18T01:14:23.183463+00:00 — Pre-publication evidence checks

Command: `python3 -m scripts.evidence_gate`

```text
PASS | privacy patterns | index, tracked files and HEAD history
PASS | honesty checks | replay, scores, source links and simulated faults
LIMIT | a complete response can still misread the speaker
Human review and signature are separate. No signature issued.
Audit: reports/gate-20261218T011423183463Z.json
```

## 2026-12-18T06:17:22.893280+00:00 — Insight review

Command: python3 -m scripts.insight

    offline | synthetic | 5 findings | 40/40 links checked
    F01 | contradicted | exact_match | 3 review cues
    F02 | insufficient_evidence | exact_match | 1 review cues
    F03 | insufficient_evidence | exact_match | 0 review cues
    F04 | insufficient_evidence | wrong_participant | 0 review cues
    F05 | supported | exact_match | 0 review cues
    Audit: reports/insight-20261218T061722893280Z.json
    Report: reports/insight-20261218T061722893280Z.html

## 2026-12-18T06:17:22.938915+00:00 — Insight review

Command: python3 -m scripts.insight --benchmark

    offline | synthetic | 12 findings | 180/180 links checked
    T01 | insufficient_evidence | not_applicable | 0 review cues
    T02 | contradicted | not_applicable | 5 review cues
    T03 | insufficient_evidence | not_applicable | 2 review cues
    T04 | supported | exact_match | 0 review cues
    T05 | insufficient_evidence | wrong_participant | 0 review cues
    T06 | insufficient_evidence | not_applicable | 2 review cues
    T07 | insufficient_evidence | not_applicable | 0 review cues
    T08 | contradicted | not_found | 0 review cues
    T09 | insufficient_evidence | not_applicable | 0 review cues
    T10 | supported | not_applicable | 0 review cues
    T11 | contradicted | not_applicable | 3 review cues
    T12 | insufficient_evidence | exact_match | 0 review cues
    Audit: reports/insight-20261218T061722938915Z.json
    Report: reports/insight-20261218T061722938915Z.html

## 2026-12-18T06:17:22.995580+00:00 — Insight review

Command: python3 -m scripts.insight --saved

    saved | synthetic | 12 findings | 180/180 links checked
    T01 | supported | not_applicable | 0 review cues
    T02 | contradicted | not_applicable | 5 review cues
    T03 | insufficient_evidence | not_applicable | 2 review cues
    T04 | supported | exact_match | 0 review cues
    T05 | insufficient_evidence | wrong_participant | 0 review cues
    T06 | insufficient_evidence | not_applicable | 2 review cues
    T07 | supported | not_applicable | 0 review cues
    T08 | contradicted | not_found | 0 review cues
    T09 | insufficient_evidence | not_applicable | 0 review cues
    T10 | supported | not_applicable | 0 review cues
    T11 | contradicted | not_applicable | 3 review cues
    T12 | insufficient_evidence | exact_match | 0 review cues
    Audit: reports/insight-20261218T061722995580Z.json
    Report: reports/insight-20261218T061722995580Z.html

## 2026-12-18T06:17:23.060178+00:00 — Insight review

Command: python3 -m scripts.insight_eval

    Supplemental | synthetic | post-hoc | frozen v2 agreement
    Run 1 | local_rules | verdict 10/12 | quoted 4/4 | omission cues 3/3
    Verdict misses | T01, T07
    T11 | E-P02-Q2 | schedule fit | found
    T11 | E-P03-Q2 | public transit access | found
    T11 | E-P04-Q2 | venue accessibility | found
    SIMULATION ONLY | T05 | supported -> insufficient_evidence | wrong_participant
    Coverage measures returned rows. Inspect meaning by hand.
    Audit: reports/supplement-20261218T061723060178Z.json

## 2026-12-18T06:17:23.092945+00:00 — Insight review

Command: python3 -m scripts.insight_check

    PASS | limited privacy pattern screen | 107 files
    PASS | frozen data hashes, missing answer and false attribution controls
    PASS | Ran 155 tests in 1.264s
    PASS | offline | 40/40 links | JSON and HTML replay | insight-20261218T061722893280Z.json
    PASS | offline | 180/180 links | JSON and HTML replay | insight-20261218T061722938915Z.json
    PASS | saved | 180/180 links | JSON and HTML replay | insight-20261218T061722995580Z.json
    Supplemental | synthetic | post-hoc | frozen v2 agreement
    Run 1 | local_rules | verdict 10/12 | quoted 4/4 | omission cues 3/3
    Verdict misses | T01, T07
    T11 | E-P02-Q2 | schedule fit | found
    T11 | E-P03-Q2 | public transit access | found
    T11 | E-P04-Q2 | venue accessibility | found
    SIMULATION ONLY | T05 | supported -> insufficient_evidence | wrong_participant
    Coverage measures returned rows. Inspect meaning by hand.
    Audit: reports/supplement-20261218T061723060178Z.json
    PASS | offline checks finished | no model, signature or publication
    Audit: reports/workbench-check-20261218T061723092945Z.json

## 2026-12-18T06:17:25.141332+00:00 — Pre-publication evidence checks

Command: `python3 -m scripts.evidence_gate`

```text
PASS | privacy patterns | index, tracked files and HEAD history
PASS | honesty checks | replay, scores, source links and simulated faults
LIMIT | a complete response can still misread the speaker
Human review and signature are separate. No signature issued.
Audit: reports/gate-20261218T061725141332Z.json
```

## 2026-12-18T07:52:19.742563+00:00 — Pre-publication evidence checks

Command: `python3 -m scripts.evidence_gate`

```text
PASS | privacy patterns | index, tracked files and HEAD history
PASS | honesty checks | replay, scores, source links and simulated faults
LIMIT | a complete response can still misread the speaker
Human review and signature are separate. No signature issued.
Audit: reports/gate-20261218T075219742563Z.json
```

## 2026-12-18T07:52:21.435918+00:00 — Insight review

Command: python3 -m scripts.insight

    offline | synthetic | 5 findings | 40/40 links checked
    F01 | contradicted | exact_match | 3 review cues
    F02 | insufficient_evidence | exact_match | 1 review cues
    F03 | insufficient_evidence | exact_match | 0 review cues
    F04 | insufficient_evidence | wrong_participant | 0 review cues
    F05 | supported | exact_match | 0 review cues
    Audit: reports/insight-20261218T075221435918Z.json
    Report: reports/insight-20261218T075221435918Z.html

## 2026-12-18T07:52:21.467295+00:00 — Insight review

Command: python3 -m scripts.insight --benchmark

    offline | synthetic | 12 findings | 180/180 links checked
    T01 | insufficient_evidence | not_applicable | 0 review cues
    T02 | contradicted | not_applicable | 5 review cues
    T03 | insufficient_evidence | not_applicable | 2 review cues
    T04 | supported | exact_match | 0 review cues
    T05 | insufficient_evidence | wrong_participant | 0 review cues
    T06 | insufficient_evidence | not_applicable | 2 review cues
    T07 | insufficient_evidence | not_applicable | 0 review cues
    T08 | contradicted | not_found | 0 review cues
    T09 | insufficient_evidence | not_applicable | 0 review cues
    T10 | supported | not_applicable | 0 review cues
    T11 | contradicted | not_applicable | 3 review cues
    T12 | insufficient_evidence | exact_match | 0 review cues
    Audit: reports/insight-20261218T075221467295Z.json
    Report: reports/insight-20261218T075221467295Z.html

## 2026-12-18T07:52:21.517133+00:00 — Insight review

Command: python3 -m scripts.insight --saved

    saved | synthetic | 12 findings | 180/180 links checked
    T01 | supported | not_applicable | 0 review cues
    T02 | contradicted | not_applicable | 5 review cues
    T03 | insufficient_evidence | not_applicable | 2 review cues
    T04 | supported | exact_match | 0 review cues
    T05 | insufficient_evidence | wrong_participant | 0 review cues
    T06 | insufficient_evidence | not_applicable | 2 review cues
    T07 | supported | not_applicable | 0 review cues
    T08 | contradicted | not_found | 0 review cues
    T09 | insufficient_evidence | not_applicable | 0 review cues
    T10 | supported | not_applicable | 0 review cues
    T11 | contradicted | not_applicable | 3 review cues
    T12 | insufficient_evidence | exact_match | 0 review cues
    Audit: reports/insight-20261218T075221517133Z.json
    Report: reports/insight-20261218T075221517133Z.html

## 2026-12-18T07:52:21.568696+00:00 — Insight review

Command: python3 -m scripts.insight_eval

    Supplemental | synthetic | post-hoc | frozen v2 agreement
    Run 1 | local_rules | verdict 10/12 | quoted 4/4 | omission cues 3/3
    Verdict misses | T01, T07
    T11 | E-P02-Q2 | schedule fit | found
    T11 | E-P03-Q2 | public transit access | found
    T11 | E-P04-Q2 | venue accessibility | found
    SIMULATION ONLY | T05 | supported -> insufficient_evidence | wrong_participant
    Coverage measures returned rows. Inspect meaning by hand.
    Audit: reports/supplement-20261218T075221568696Z.json

## 2026-12-18T07:52:21.603431+00:00 — Insight review

Command: python3 -m scripts.insight_check

    PASS | limited privacy pattern screen | 125 files
    PASS | frozen data hashes, missing answer and false attribution controls
    PASS | Ran 174 tests in 1.137s
    PASS | offline | 40/40 links | JSON and HTML replay | insight-20261218T075221435918Z.json
    PASS | offline | 180/180 links | JSON and HTML replay | insight-20261218T075221467295Z.json
    PASS | saved | 180/180 links | JSON and HTML replay | insight-20261218T075221517133Z.json
    Supplemental | synthetic | post-hoc | frozen v2 agreement
    Run 1 | local_rules | verdict 10/12 | quoted 4/4 | omission cues 3/3
    Verdict misses | T01, T07
    T11 | E-P02-Q2 | schedule fit | found
    T11 | E-P03-Q2 | public transit access | found
    T11 | E-P04-Q2 | venue accessibility | found
    SIMULATION ONLY | T05 | supported -> insufficient_evidence | wrong_participant
    Coverage measures returned rows. Inspect meaning by hand.
    Audit: reports/supplement-20261218T075221568696Z.json
    PASS | offline checks finished | no model, signature or publication
    Audit: reports/workbench-check-20261218T075221603431Z.json

## 2026-12-18T08:26:25.597907+00:00 — Pre-publication evidence checks

Command: `python3 -m scripts.evidence_gate`

```text
PASS | privacy patterns | index, tracked files and HEAD history
PASS | honesty checks | replay, scores, source links and simulated faults
LIMIT | a complete response can still misread the speaker
Human review and signature are separate. No signature issued.
Audit: reports/gate-20261218T082625597907Z.json
```

## 2026-12-18T08:26:27.329801+00:00 — Insight review

Command: python3 -m scripts.insight

    offline | synthetic | 5 findings | 40/40 links checked
    F01 | contradicted | exact_match | 3 review cues
    F02 | insufficient_evidence | exact_match | 1 review cues
    F03 | insufficient_evidence | exact_match | 0 review cues
    F04 | insufficient_evidence | wrong_participant | 0 review cues
    F05 | supported | exact_match | 0 review cues
    Audit: reports/insight-20261218T082627329801Z.json
    Report: reports/insight-20261218T082627329801Z.html

## 2026-12-18T08:26:27.363130+00:00 — Insight review

Command: python3 -m scripts.insight --benchmark

    offline | synthetic | 12 findings | 180/180 links checked
    T01 | insufficient_evidence | not_applicable | 0 review cues
    T02 | contradicted | not_applicable | 5 review cues
    T03 | insufficient_evidence | not_applicable | 2 review cues
    T04 | supported | exact_match | 0 review cues
    T05 | insufficient_evidence | wrong_participant | 0 review cues
    T06 | insufficient_evidence | not_applicable | 2 review cues
    T07 | insufficient_evidence | not_applicable | 0 review cues
    T08 | contradicted | not_found | 0 review cues
    T09 | insufficient_evidence | not_applicable | 0 review cues
    T10 | supported | not_applicable | 0 review cues
    T11 | contradicted | not_applicable | 3 review cues
    T12 | insufficient_evidence | exact_match | 0 review cues
    Audit: reports/insight-20261218T082627363130Z.json
    Report: reports/insight-20261218T082627363130Z.html

## 2026-12-18T08:26:27.418120+00:00 — Insight review

Command: python3 -m scripts.insight --saved

    saved | synthetic | 12 findings | 180/180 links checked
    T01 | supported | not_applicable | 0 review cues
    T02 | contradicted | not_applicable | 5 review cues
    T03 | insufficient_evidence | not_applicable | 2 review cues
    T04 | supported | exact_match | 0 review cues
    T05 | insufficient_evidence | wrong_participant | 0 review cues
    T06 | insufficient_evidence | not_applicable | 2 review cues
    T07 | supported | not_applicable | 0 review cues
    T08 | contradicted | not_found | 0 review cues
    T09 | insufficient_evidence | not_applicable | 0 review cues
    T10 | supported | not_applicable | 0 review cues
    T11 | contradicted | not_applicable | 3 review cues
    T12 | insufficient_evidence | exact_match | 0 review cues
    Audit: reports/insight-20261218T082627418120Z.json
    Report: reports/insight-20261218T082627418120Z.html

## 2026-12-18T08:26:27.467939+00:00 — Insight review

Command: python3 -m scripts.insight_eval

    Supplemental | synthetic | post-hoc | frozen v2 agreement
    Run 1 | local_rules | verdict 10/12 | quoted 4/4 | omission cues 3/3
    Verdict misses | T01, T07
    T11 | E-P02-Q2 | schedule fit | found
    T11 | E-P03-Q2 | public transit access | found
    T11 | E-P04-Q2 | venue accessibility | found
    SIMULATION ONLY | T05 | supported -> insufficient_evidence | wrong_participant
    Coverage measures returned rows. Inspect meaning by hand.
    Audit: reports/supplement-20261218T082627467939Z.json

## 2026-12-18T08:26:27.501587+00:00 — Insight review

Command: python3 -m scripts.insight_check

    PASS | limited privacy pattern screen | 136 files
    PASS | frozen data hashes, missing answer and false attribution controls
    PASS | Ran 181 tests in 1.120s
    PASS | offline | 40/40 links | JSON and HTML replay | insight-20261218T082627329801Z.json
    PASS | offline | 180/180 links | JSON and HTML replay | insight-20261218T082627363130Z.json
    PASS | saved | 180/180 links | JSON and HTML replay | insight-20261218T082627418120Z.json
    Supplemental | synthetic | post-hoc | frozen v2 agreement
    Run 1 | local_rules | verdict 10/12 | quoted 4/4 | omission cues 3/3
    Verdict misses | T01, T07
    T11 | E-P02-Q2 | schedule fit | found
    T11 | E-P03-Q2 | public transit access | found
    T11 | E-P04-Q2 | venue accessibility | found
    SIMULATION ONLY | T05 | supported -> insufficient_evidence | wrong_participant
    Coverage measures returned rows. Inspect meaning by hand.
    Audit: reports/supplement-20261218T082627467939Z.json
    PASS | offline checks finished | no model, signature or publication
    Audit: reports/workbench-check-20261218T082627501587Z.json
