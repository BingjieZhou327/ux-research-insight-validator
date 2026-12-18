# Insight review workflow

## 1. Executive summary

Check each research finding against every confirmed interview answer. Separate
attribution, evidence strength and design implications. Preserve the earlier
paired experiment. Hand unresolved meaning to the reviewer.

## 2. Required reads

1. Read the root README and the adjacent `insight.card.md`.
2. Inspect `data/development/insight_demo.json` and compare speaker, source and quote.
3. Read `validation.md` here and `../comparison.md` for the distinction between the two evaluations.
4. Inspect `RUN_LOG.md` and the latest linked audits before reporting a result.
5. For a repository release read the existing `VERIFIED_DATA.md` and `FRICTIONAL.md` as well.

## 3. Phase gates

| Gate | Continue when | Failure path |
|---|---|---|
| Input | Fictional release data or an authorized de-identified local session, allowed fields, distinct IDs, complete answers and confirmed claims | Withhold output, remove sensitive text or repair the input and restart |
| Control | Speaker mutation rejected, incomplete roster blocked, frozen hashes and tests pass | Keep the stopped audit. Resolve the failing test before use |
| Inference | Explicit permission, synthetic inputs only, all rows and labels present | Stop. Never backfill missing rows or substitute example judgments |
| Handoff | JSON replays, linked excerpts match, a reviewer understands the limitations | Withhold mismatches and inspect the recorded source. Repair bad excerpts before use |
| Publication | Project checks pass and a human has inspected the publication scope | Keep results local until the reviewer resolves issues |

## 4. Primary stored tools

Run `scripts/insight_check.py` for offline controls and evidence. Use
`scripts/insight.py` for one report and `scripts/insight_app.py` through
`start.py` for editing. Inspect `scripts/insight_rules.py` for rules.
For files, inspect `scripts/study_files.py`, `scripts/study_import.py`, `scripts/study_match.py` and `scripts/studio.html`.
Use `scripts/insight_eval.py` only for supplemental comparisons.

## 5. Workflow

From the root, run these commands in order. Stop after any error.

```sh
python3 -m scripts.insight_check
python3 start.py
```

Choose New analysis. Import `data/development/library/interviews.csv` and
`data/development/library/report.md`. Verify the proposed speaker IDs, all
five answers and five findings. Run the 25 checks offline. Inspect LIB-02,
attach a reviewer link and export a full workspace outside the project.
Use Back to revisit Findings, then Sources. Use browser Forward twice.
Verify the same selected finding, decision, notes and source link. Use
Home, Demo and Analysis and confirm the two reviews keep separate notes.
Change a source and check that Review stays unavailable until you restore
the earlier sources or run the revised study. Check that Open workspace
can restore the file from each view. Check the compact menu on a narrow
screen. Back should remain outside the menu.
Reopen that file and compare the decision with its source. The smoke test
`python3 tests/launch_smoke.py` also exercises import and tamper rejection.

Return home. Choose Try Tonightly demo. Open F02 and compare the cited wording to the entire answer. Inspect the
design cue. In Edit study, change the privacy feature from missing to
included. Run offline. Check that the proposal changes while the answer
and source remain the same. Stop the server with Control-C.

To review every supplied benchmark answer without labels, run
`python3 -m scripts.insight --benchmark --open`. Use
`python3 -m scripts.insight_eval` for the separate offline comparison.
For an offline inspection of the original recorded judgments run `python3 -m scripts.insight --saved`.
Use the optional live commands in the human card only with quota
authorization. Do not rewrite the primary experiment.
In the integrated Git checkout, run `python3 -m scripts.evidence_gate`
with the reviewed changes staged before publication.

## 6. Output contract

Report the mode, input provenance and scope, command, UTC, audit and report filenames,
coverage numerator and denominator. For each finding provide its ID,
wording, citation status, matching source IDs and speaker, full set of
relations, support, counterevidence, proposed omissions, quarantined
items, design hypotheses and next action. Return the failed stage and a
safe correction on failure. Keep `human_review_required` true.

## 7. Verification checks

Run `python3 -m scripts.insight --verify "$audit"` with `audit` set to the
printed review JSON. For a supplement use `python3 -m scripts.insight_eval
--verify "$supplement"`. Match input and code hashes, compare the source
roster to every relation map and follow the actual quoted passages.
Audit labels after collection only. Review unexpected model names and
all discrepancies, including the two local paraphrase misses.

## 8. Logging rules

Preserve the automatic UTC, command and audit entry. Keep de-identified sessions in memory only. Never send them to a model or write them to a run log. Keep synthetic custom/browser
runs under ignored `data/private/insights/`. Public commands log at the root.
Use this manual recovery format if file creation itself failed.

```text
UTC / stage
Action and exit status
Safe error or audit path
Correction and next verification
```

Never paste private inputs, secrets or sign-in details into the repository or any public channel. Update this recipe
and the adjacent human card together.

## 9. Stop conditions

Stop on unknown data provenance, privacy hits, changed frozen inputs,
missing IDs, malformed model output, mismatch on replay, unapproved live
use, missing artifacts or failed tests. Never sign or certify for a human.
Never report a cue as measured impact or compare the local screen to the
original paired run as if they shared a protocol.
