# Tonightly pilot review instructions

Follow the [editable study workflow](workbench/AGENTS.md) for new studies. The instructions here cover the original experiments.

## 1. Executive summary

Check the supplied summary drafts against the fictional Tonightly interviews.
Report source matches, missing citations, retained passages and proposal gaps
separately. Leave interpretation and approval to a human researcher.

## 2. Required reads

Read these in order from the repository root.

1. Read `README.md` for scope and `docs/review.card.md` for limits.
2. Inspect `data/development/transcripts.json` for the synthetic marker, dataset ID, question and speakers.
3. Compare `data/development/viewpoints.json` to the turns. Treat the summaries and selected passages as proposed examples.
4. Read `data/development/designs.json` for assumptions, rules and tasks.
5. Check `FRICTIONAL.md` for prior failures and `RUN_LOG.md` for the last command. Use a fresh run for new conclusions.

## 3. Phase gates

| Gate | Continue when | On failure |
| --- | --- | --- |
| Inputs | Only the fictional development files are in use and contain no sensitive material. | Stop before running. Isolate private material and ask the maintainer to review the files. |
| Regression | The full test command exits zero and discovers the integration tests. | Preserve the failure output without sensitive content. Fix the failing check before review. |
| Evidence | Each submitted citation matches its source, speaker and wording. Topic and design inputs agree. | Inspect the stopped audit. Correct the original mismatch and rerun. Never silently drop a citation. |
| Output | The current JSON and HTML share one timestamp and the audit records the command and input hashes. | Withhold the handoff. Check paths, write access and the template, then rerun. |
| Interpretation | A reviewer can follow each reported observation to the same run and its source. | Flag unresolved meaning or usability for a human. Do not claim that the result was verified by a person. |

## 4. Primary stored tools

Use `scripts/validate.py` as the entry point. It uses `citation_checker.py`
and the scope, viewpoint and design probes under `scripts/`. The recorder in
`scripts/pilot.py` writes the audit, HTML report and run log. Use the existing
code for counts. Do not generate counts by reading prose.

## 5. Workflow

Run each command from the project root. Inspect the result before continuing.

```sh
git status --short --branch
python3 -m unittest discover -s tests -v
python3 -m scripts.validate
```

Read the exact audit printed by the final command. Open the matching local
HTML page if a browser is available. Compare Clipped to Restored for P04
with A fixed, then compare A to B with Restored fixed. Check Universal
independently for missing speakers. Do not load the evaluation labels.

For the separate reminder demonstration, read
`data/development/reminder_examples.json` and run
`python3 -m scripts.validate --full-scan`. Compare each roster with the
checked source IDs in the printed audit. Stop if an answer is absent, stale,
unreadable or missing an annotation. Withhold the entire report on failure.
Report support and counterevidence together when both occur. Describe the
relations as supplied example inputs. Do not generalize to semantic accuracy.

For a model comparison use `python3 -m scripts.semantic_probe` locally.
Inspect the preview first. Stop if the model prompt contains labels, scenario
names, private data or formal references. Only on an authorized development
run with school login, run `python3 -m scripts.semantic_probe --live` once.
Use the semantic audit and terminal output. Reject missing, extra or duplicate
row IDs and unrecognized relations. Never substitute an example's annotation.
Keep both columns labeled as aggregations of the same model response.
Record mismatches for human review. Do not report a formal accuracy score.

## 6. Output contract

On success, return the audit and review paths, dataset and question IDs,
draft ID, cited speaker count and denominator, retained excerpt count and
denominator, missing speaker IDs for a triggered scope warning, and the
selected proposal's missing and unspecified features. Cite the matching
source IDs. Label impacts as hypotheses and keep `human_review_required`.

On a stopped run, give only the failure stage, audit path if available and
next corrective action. Do not present an earlier report as current.

## 7. Verification checks

- Match the command and UTC time to `RUN_LOG.md`. Check each hash in `sha256` against that run's files.
- Recount distinct IDs in `drafts[case].verified_speakers` against `participants`. Count true `excerpt_found` values against all entries in `views`.
- Trace the P04 condition to `D-P04-Q1`. Check the citation text itself before interpreting the summary.
- Match the selected draft and proposal in `comparisons`. Confirm that a missing or null feature stays unspecified.
- Preserve `semantic_verdict = not_evaluated`. Passing tests do not measure real user impact.

## 8. Logging rules

Keep the recorder's actual command, output and audit path intact. If an
operator needs to record a failed preflight or missing artifact, append this
template to `RUN_LOG.md` using observed values. Redact private text and keys.
Document changes and the reason for each correction in `FRICTIONAL.md`.

```text
## <UTC time> — <stage>
Command or manual check: <actual action>
Observed result: <exit status or precise reason for stopping>
Evidence: <relative path or unavailable>
Next action: <correction or open question for reviewer>
```

## 9. Stop conditions

Stop on private or unexpected inputs, exposure of evaluation labels, failed
tests, a nonzero run, inconsistent records, missing outputs or changed inputs
since the audit. Never sign an attestation, claim measured impact or invent
a semantic verdict. Keep this file and the human card in the same commit
when changing their shared workflow.

For the separate offline reference check, run `python3 -m scripts.check_review`.
Use the version digest and counts only. Stop if it fails, a private export
is tracked or a reference appears in model inputs. This check authorizes
no freeze, evaluation or attestation.

Reference version control is a separate administrative task. Use
`python3 -m scripts.reference_version --preview` before a decision and
`python3 -m scripts.reference_version --verify` to check an existing lock.
Leave the freeze decision to the student. Stop on missing approval or
digest mismatch. Never send the scoring rows, manifest or audits to a model.

### Frozen comparison workflow

Read docs/comparison.md first. Check Git status and run the offline suite.
Run `python3 -m scripts.reference_version --verify` and
`python3 -m scripts.paired_eval`. Stop on any failed gate or prompt leakage.
After authorization for school quota, run `python3 -m scripts.paired_eval --live`
once. Keep both replies and settings in the pair audit. Score the exact
complete file with `python3 -m scripts.score_pair reports/pair-TIMESTAMP.json`,
replacing the path with the printed audit. Compare both verdict counts,
the quoted subset and the gains and losses to the per-case flags. If
model identity is uncertain, disclose that limitation. Keep failed
attempts and do not pass a partial pair to the scorer.

For post-run sensitivity only, use `python3 -m scripts.review_pair`
with the actual live pair and score paths in reports/paired-terminal.txt.
Stop if the paths are ambiguous or replay disagrees with the recorded
score. Keep the v2 result primary. Never replace the original run or
interpret the draft scores as a separate model experiment.

For the original live pair only, run `python3 -m scripts.honest_run`
offline after the evidence and analysis code have been committed. Require
a clean source check and score replay. Stop if either structural fault
passes or if the inputs do not match. Record the complete but semantically
false relation separately as a limitation. Never score simulated faults,
approve human review or replace the first pair.

Before release, read VERIFIED_DATA.md and inspect the staged file list.
Run `python3 -m scripts.evidence_gate` with a full checkout, matching index
and working files. Inspect the new gate audit and RUN_LOG.md. Stop before
release on a privacy hit, altered evidence or missing human review. Keep
sensitive details out of logs. Never select a signature, mark a review box
or infer student approval from an automated result.
