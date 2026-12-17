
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
