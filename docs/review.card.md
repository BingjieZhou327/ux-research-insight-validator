# Reviewing a Tonightly finding

For importing interviews, replaying the saved study and exporting review notes, see the [workbench guide](workbench/insight.card.md).

Use the report before turning a claim about event discovery into a feature
recommendation. It shows who was quoted and lets you compare a draft with
the full answer and a proposed design.

## Run it

Use Python 3.10+ from the repository root. The code and tests use the
standard library and work offline. Use a browser with JavaScript for the
interactive page. Keep private interviews out of this synthetic pilot.

| Command | What to look for |
| --- | --- |
| `git status --short --branch` | Check which files changed before running. Stop if real interviews or credentials are present. |
| `python3 -m unittest discover -s tests -v` | Check that the integration tests run and the suite ends in OK. Resolve any failure before proceeding. |
| `python3 -m scripts.validate` | Read the terminal summary and open the local HTML path printed beside Review. |
| `python3 -m scripts.validate --open` | Use this form on a desktop to generate and open the review in one step. |
| `python3 -m scripts.validate --full-scan` | Compare complete fictional interviews with a fixed quote and different surrounding evidence. The program processes every answer before generating the report. Append `--open` to open it automatically. |
| `python3 -m scripts.semantic_probe` | Preview the synthetic batch offline in a Git checkout. Inspect the prompt in the JSON. |
| `python3 -m scripts.semantic_probe --live` | With Claude Code signed into the school account and an internet connection, send one batch of synthetic text. This uses account quota. |

Each review writes a timestamped JSON audit under `reports/` and appends
the command and output to `RUN_LOG.md`. The desktop reviews produce HTML. The semantic comparison prints a table
and saves JSON only. A rejected input produces a stopped audit without a new page.
The page embeds the original responses. Check the contents before sharing.

## Try one comparison

1. In **Clipped**, select **P04** and **A**. Read the highlighted condition at the end of the original response. The shortened quote matches the source, but it loses the condition.
2. Select **Restored**. The speaker count stays fixed while one more selected passage is present. Proposal A still omits privacy controls.
3. Select **B**. The proposal now lists those controls. Ask someone to find and use them in a prototype before claiming they work.

The reminder example uses AI-authored relations for every answer. The
program counts processed answers and combines these supplied relations.
If the same person supplies opposing evidence elsewhere, the report
shows both source IDs. The coverage count says nothing about accuracy.

## Check the live comparison

Read the model text in the semantic audit. Match each neutral token to the
interview number and source ID in the source map. Both columns use those
same predictions. Inspect the original answers if adding a second turn
changes a decision. A model can assign the wrong meaning to an exact quote.

## What the evidence supports

The checker verifies the source ID, speaker and contiguous wording after
whitespace and outer quotation mark normalization. It counts cited speakers
and checks for passages selected from themes assigned to a single speaker.
It reads feature flags from the supplied design proposals.

People must judge whether the selected themes are fair, whether a summary
preserves meaning and whether an actual product is usable. A flagged omission
can also occur when a draft paraphrases an idea accurately. The pilot has no
formal accuracy score.

## Failure modes and recovery

| Failure mode | What you may see | What to do |
| --- | --- | --- |
| Incomplete transcript | The reminder run stops without a new page. | Check the named scenario and answer. Restore the reviewed records and run again. An incomplete scan cannot justify an evidence judgment. |
| Model output error | Missing IDs, extra rows or invalid relations stop the batch. | Check the stop reason. Keep that run separate and do not silently use the demo labels. |
| Drift | The draft or rules changed since the audit. | Run again and compare the new input hashes before using the counts. |
| Contract-violation | A real quote has the wrong speaker or source. The review stops. | Check the original turn, repair the attribution and rerun. |
| Scope blind spot | A claim such as “Everyone agreed” triggers no warning. | Check broad claims manually. The rule only catches opening “All participants” or “Every participant”. |
| Truncated condition | Every speaker is cited but the excerpt loses a qualification. | Read the complete response and restore the qualifier if relevant. |
| Unspecified feature | A missing or null flag appears as Unspecified. | Ask the designer for evidence before classifying the feature. |
| Stale page | A stopped run leaves an earlier HTML file in the reports folder. | Use the paths printed by the current run. A failed run has no new page. |

For reproducible checks and stop conditions, see [the operating instructions](AGENTS.md).

## Check a reference candidate

Run `python3 -m scripts.check_review` offline. Compare the digest and counts
in the terminal with the candidate audit. Stop on a mismatch, tracked
personal exports or reference leakage into model inputs. The check does
not approve the labels, freeze them, evaluate a model or sign an attestation.

Run `python3 -m scripts.reference_version --preview` to inspect the candidate
digest. Use the README's freeze command only after the student approves
that exact version. Then run `python3 -m scripts.reference_version --verify`.
Stop on any mismatch and preserve the original files. This step does not
measure model performance or sign the data attestation.

## Compare two approaches

Read docs/comparison.md. Verify the frozen version first. Run
`python3 -m scripts.paired_eval` offline to check the input and privacy
gates. The live form `python3 -m scripts.paired_eval --live` uses two
Claude Code requests under the school account. Use the printed complete
pair path with `python3 -m scripts.score_pair reports/pair-TIMESTAMP.json`.
Check the denominators and inspect both gains and losses. A missing
relation stops scoring. Model drift limits interpretation to counts.
Preserve failure logs and avoid resampling to improve a score.

For a side-by-side audit, run `python3 -m scripts.review_pair --open`
offline. Inspect the changed reference cases, both speakers' original
words and the two saved verdicts. A changed ordering under another
reference would show sensitivity to that decision. These additional
calculations reuse the first pair. Keep the original score and note
any disagreement. A replay failure requires checking the source audits.

Run `python3 -m scripts.honest_run` offline to check the first recorded
comparison. Open the printed Markdown report. Check that deleting one
relation blocks a verdict and changing a prediction blocks scoring.
Then examine the deliberate wrong-speaker simulation. A plausible but
incorrect relation may survive the format checks. Read the cited speaker's
words and flag any conflict before making a design decision.

Before sharing, inspect the index and run `python3 -m scripts.evidence_gate`
offline. Compare the new gate audit's evidence.views with VERIFIED_DATA.md.
Resolve a privacy warning locally. A failed replay blocks release. A clean
scan can still miss personal details. Read the proposed statement and
review the source excerpts before supplying your own signature.
