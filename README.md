# UX Research Insight Validator

## Purpose

Can a correct quote lead a UX researcher to the wrong conclusion?
Import your own interviews and a draft report. The Validator checks each confirmed finding against every supplied interview
answer. It shows whose words were quoted, how much support the claim has
and which perspectives could change a design decision.

## Install

Use Python 3.10+ and a modern browser with JavaScript. TXT, Markdown,
CSV and DOCX work with Python alone. For a selectable PDF, the app tries
pdftotext, then native PDFKit on macOS or an installed pypdf on other
systems. If unavailable, paste the text. No login or key is needed offline.

For a source ZIP, extract it and open a terminal beside `start.py`.
For branch history, install Git and use the [PR #1 branch](https://github.com/BingjieZhou327/ux-research-insight-validator/pull/1).
Check that `start.py` is present in your version.

```sh
git clone --branch contrib/bingjie-z-insight-validator https://github.com/BingjieZhou327/ux-research-insight-validator.git
cd ux-research-insight-validator
python3 --version
```

## Usage

```sh
python3 start.py
```

Keep Terminal open. If the browser stays closed, open the printed local
address. Press Control-C to stop the server.

### Moving around the local app

**Home** and the logo take you to the start page. **Analysis** resumes
your current step. **Demo** opens a separate example. The top bar stays in
place throughout. On small screens, open the menu for these three links.

Use **Back** or browser Back and Forward to retrace your steps. The
**Sources**, **Findings** and **Review** steps take you straight to
available work. Editing an input makes its previous results unavailable
until you restore the original inputs or check the revised ones. **Return
to review** opens the existing results without repeating the analysis.

The current tab keeps your work when you switch pages. Before refreshing,
closing the tab or replacing a study, choose **Export review** and
**Save full workspace**. This saves the confirmed study and review notes.
Keep the original import files separately. Use **Open workspace** in the
top bar to reopen a saved review. The **…** button next to **Export
review** contains study and audit downloads and **Load review**.

### Example with a new study

1. Choose **New analysis**. Upload or paste the complete interview transcripts on the left. Add a research report on the right. For a fictional library reservation study use [interviews.csv](data/development/library/interviews.csv) and [report.md](data/development/library/report.md). Leave local processing selected.
2. Choose **Preview findings**. Check the answers, questions, IDs and quotations against the imported text. Remove non-findings, split combined claims and add anything missing. Optionally describe design features.
3. Choose **Confirm & analyze**. The library example has five answers and five findings. Inspect the 25 pairs. In F01, R2 explicitly disagrees with a group claim. In F02, the quotation belongs to R1. Find the exact reply about email reminders in F03.
4. Click an answer ID and use **Your evidence** to attach a passage and its role. Use **Design impact** to inspect conditions and **Review** to keep, rewrite, remove or follow up. Human links and edits leave the computed results intact.
5. Choose **Export review**. The printable brief includes selected passages. Open it locally to print or save as PDF. Markdown includes every answer. **Save full workspace** keeps the analysis and notes together. Choose **Open workspace** in the top bar to resume.
6. For a separate example, choose **Try Tonightly demo**. Open F02 to see a dropped privacy condition. **Replay saved study** opens the earlier comparison at T05. Check the source of the quote in T12 and what that sentence can actually establish.

| Data and method | What runs | Where data goes |
|---|---|---|
| De-identified, default | Local extraction, quote checks, scope and wording rules, ranked passages, researcher review | This session only. Export explicitly to keep a copy. |
| Fictional, offline | Same local workflow. Also allows the synthetic examples | Local run files in ignored `data/private/insights/` |
| Fictional, optional Claude Code | Two independent choices. Select verbatim passages from the report and/or judge every answer against every confirmed finding | Separate confirmation for each call. Uses your signed-in CLI and internet. |
| Saved study | Replays the original comparison with its recorded inputs | Local, no model request |

Use only authorized, de-identified material. Remove personal details before
import. Keep files and exports outside the repository and private. This
single-user application has no account service, cloud storage or automatic
session recovery. Do not expose the server on a network. Use fictional text
for any shared demo. The app has no built-in OCR or audio transcription.

## Test and reproduce

In a fresh directory, run the following without a model or API key.
The last two commands append log entries and create timestamped reports.
The second includes the tests, the pilot, a local comparison, a replay of
the original pair and deliberate failure checks.

```sh
python3 -m unittest discover -s tests -v
python3 -m scripts.insight_check
python3 -m scripts.insight --saved
```

Open the printed HTML locally or append `--open` to the last command.
Run `python3 tests/launch_smoke.py` to exercise the real local server.
To check the browser logic with stub elements, optionally use Node 18+
and `node tests/insight_ui.cjs`. The Node suite does not test visual layout.
For a release, run `python3 -m scripts.evidence_gate` in a full Git
checkout **before** any command that changes tracked files, or after
reviewing and staging changes. Inspect any failure before proceeding.

## Validation and design decisions

| Question | Recorded result | Where to check |
|---|---|---|
| Did the original comparison agree with the reviewed reference? | Direct 11/12, Validator 12/12. Both matched 4/4 citation statuses. The order reverses under the draft. Both matched all 11 unchanged verdicts. | [Original capture](reports/paired-terminal.txt) and [sensitivity analysis](reports/honest-20261217T220423707993Z.md) |
| What can a local wording screen catch? | 10/12 verdicts, 4/4 quoted cases and 3/3 targeted source and topic cues for T11. It missed T01 and T07, two paraphrased group claims. | [Offline check](reports/workbench-terminal.txt) and `python3 -m scripts.insight_eval` |
| Can an incorrect relation survive a complete response? | A false T05 support tag passed the old aggregation. The new verbatim check removes that support. The wrong-speaker flag remains. | Run the same offline check. The simulation has its own record and never enters a score. |

T05 concerns wording that P05 used. P01 also wanted the whole price.
Flagging a wrong speaker separately avoids attributing an opposite
preference to P01. In T12, knowing the event price tells us too little
about paying for a subscription. A missing relation stops the review.
An unmentioned preference stays unknown after a complete check.
A person reviews the passages and decides how to revise the finding.

The primary experiment used a single paired run on synthetic cases. The
new offline screen was developed with those cases already visible. Its cue
count measures source and topic matches. Neither comparison establishes
general accuracy, independent validation or actual product impact.

See [how to use the editor](docs/workbench/insight.card.md),
[the workflow for an agent](docs/workbench/AGENTS.md) and
[the new evidence boundary](docs/workbench/validation.md).
The first [signed attestation](VERIFIED_DATA.md) covers the original
comparison only. [Decisions and failures](FRICTIONAL.md) and the
[run log](RUN_LOG.md) preserve the separate development records.

## AI use

ChatGPT assisted with implementation, synthetic examples, tests and
documentation. Claude Code supplied the original live comparison judgments. ChatGPT also implemented and tested the new local workflow. Its supplemental multi-run live protocol is optional and separate. The
student reviewed the AI-assisted reference decisions before freezing v2.
Only the optional live workflows need a network connection and a signed-in
Claude Code CLI. Keep references and review notes outside the model inputs.

## License

See the [reuse notice](LICENSE). No open-source license has been selected.

## Evidence for the first paired run

Read the [verified-data attestation](VERIFIED_DATA.md), [recorded terminal output](reports/paired-terminal.txt)
and [run log](RUN_LOG.md). The reference decision for T05 changes the
ordering. Inspect the sensitivity report before interpreting the comparison.

## Original pilot and research scripts

To reproduce the original read-only pilot, run `python3 -m scripts.validate`.
Use `python3 -m scripts.review_pair` for the standalone sensitivity review.
Both work offline from the supplied records. The workflows below retain the
original experimental protocol and their own output files.

### Pilot review details

Open the printed `Review` path in a browser with JavaScript enabled. On a desktop, `python3 -m scripts.validate --open` runs the same review and opens it for you. Each run writes a timestamped JSON audit under `reports/` and appends the command and output to `RUN_LOG.md`. Successful runs also save a matching HTML page. The page includes the full synthetic responses. Keep private data out of these inputs.

## Check a complete interview in one run

```sh
python3 -m scripts.validate --full-scan
```

Open the printed HTML review or append `--open` on a desktop. This separate
development example compares the same quote in four fictional interviews.
All four are processed before the page opens. The tabs switch between
finished examples. The original pilot command still works unchanged.

In `data/development/reminder_examples.json`, each scenario has its own
turns and a roster of annotations bound to the original text. Check the
`expected_ids`, `checked_ids`, `supporting_ids` and `counter_ids` in that
scenario in the JSON audit. Matching IDs measure processing coverage.
The relation assigned to each answer is an AI-authored fixture. This run
does not infer meaning from arbitrary uploaded interviews or measure accuracy.

A missing, invalid or unprocessed answer stops the report. Check the audit
for the affected scenario and answer. Only a complete run can report
insufficient evidence. See the regression tests in `tests/test_full_scan.py`.

## Optional live comparison on the reminder examples

Run the offline preview first in a Git checkout with Git installed.

```sh
python3 -m scripts.semantic_probe
```

Inspect the printed audit. The prompt contains just the speaker, claim and
groups of answer texts with neutral IDs. Each group is a different fictional
interview. Repeated turns count as occurrences. Scenario names, example
annotations, reference files and reviewer notes are excluded. Preview mode
does not produce predictions. The existing test suite runs offline.

To make a single live batch request, sign in to Claude Code with the school
account on your own computer. This command sends only the development prompt
and synthetic examples through the CLI and uses account quota. It requires
the Claude CLI on PATH, network access and a signed-in account. No API key is
required. The command runs outside the repository with built-in tools and
configured MCP servers disabled. Managed service settings can still apply.

```sh
python3 -m scripts.semantic_probe --live
```

The audit under `reports/semantic-*.json` records the exact application
prompts, flags, turn map, any model names returned by the CLI and the
successful model response text. It omits the session envelope and account
information. A malformed reply stops the comparison. Only a fingerprint of
that reply is kept if the text is available.

For each case, compare the model's relation for the cited answer alone with
the aggregation of its relations for all answers. Both columns reuse one
batch in which the model saw the full texts. This comparison isolates the
aggregation rule. It cannot measure the effect of hiding context from the
model. Repeated examples, a common claim and synthetic wording also limit
generalization. Check source IDs and meanings by hand before using a result.

## How to check the results

Compare the **Clipped** and **Restored** drafts for P04. A baseline that only counts cited speakers gives 5/5 for both. The excerpt check gives 2/3 and 3/3 because only the latter quote retains the privacy condition from `D-P04-Q1`. Hold the draft fixed and switch A to B to see which proposal lists privacy controls. In **Universal**, P01 is the only cited speaker. The four others need citations before a reviewer can check whether everyone agreed.

These are controlled development examples. Trace each count to `drafts` and `sources` in the run's JSON. The integration tests also change one speaker ID and check that the run stops before producing a design review. The separate frozen comparison is documented in [the verified-data attestation](VERIFIED_DATA.md). Independent review remains unavailable.

## Why the checks are separate

Combining the counts into one confidence score would hide cases where a quote is accurate but conditional. A missing citation leaves a question about evidence. A missing feature calls for a design review. The latter can remain open even after the quote is repaired. See [the review card](docs/review.card.md), [the agent instructions](docs/AGENTS.md) and [the decision log](FRICTIONAL.md).

## Run the individual checks

```sh
python3 citation_checker.py
python3 -m scripts.scope_probe
python3 -m scripts.viewpoint_probe
python3 -m scripts.design_probe
```

The scope probe checks citation coverage for claims beginning with “All participants” or “Every participant.” The viewpoint probe looks for selected passages from themes assigned to one speaker. The design probe compares two summaries against two proposed designs. Each probe prints the audit path and appends its output to `RUN_LOG.md`.

To reproduce the design check, compare the `clipped` and `restored` rows for the same proposal. Then compare proposals A and B for the same draft. The privacy condition comes from `D-P04-Q1` in `data/development/transcripts.json`. The theme codes in `viewpoints.json` and the proposed features, risks and usability tasks in `designs.json` are AI-assisted examples awaiting review. A dash means that the rule flagged nothing in that column. A missing or null feature appears under `Unknown`. A researcher still needs to test the actual design.

`check_citation` searches answers for the exact contiguous quote after normalizing layout whitespace and outer quotation marks. It preserves punctuation and case, and distinguishes `exact_match`, `wrong_participant` and `not_found`. Invalid IDs and empty quotes are input errors. An empty citation list gives zero cited speakers. `check_generated_evidence` checks the source ID, participant ID and quote together. A person must still decide whether a passage supports the finding.

Keep reference labels separate from the validator. Do not tune on evaluation examples or use their labels as model input.

## Inspect the proposed evaluation reference offline

Run `python3 -m scripts.check_review` in a Git checkout. This administrative
check validates the candidate inputs, source IDs and revision coverage.
It saves a dated audit and prints the version digest. See
[the review protocol](data/evaluation/README.md) before any evaluation.
Only the synthetic examples are public. Keep personal review exports
out of Git. Do not give the reference directory or review history to a model.

## Reference version control

Run `python3 -m scripts.reference_version --preview` to rebuild the reviewed
rows in memory and check both digests. The preview writes only the audit
and run log. Keep the version open until the student approves it.

After that decision, the maintainer can run
`python3 -m scripts.reference_version --freeze APPROVED_CANDIDATE_SHA256`,
substituting the exact approved digest. This adds a reproducible manifest at
`data/evaluation/frozen-v2.json`. Commit the manifest with the actual run
log and audit. The candidate README and original reference files describe
the earlier proposal and stay byte-for-byte unchanged. The manifest and
corresponding Git commit identify the scoring version.

Use `python3 -m scripts.reference_version --verify` to verify that version.
The offline scorer must use the rows returned by `reference_version.verify()`.
Only the scorer reads the assembled labels. The model must never receive
the manifest, reference files, judgments, review notes or audit logs.
Any changed decision requires a new version. These digests check integrity.
They cannot prove correctness, independent review or human authorship.

## Compare direct Claude with the Validator on frozen v2

Read [the comparison plan](docs/comparison.md). Use a Git checkout with
the protocol and scripts committed. Run the offline tests, then verify v2.

```sh
python3 -m scripts.reference_version --verify
python3 -m scripts.paired_eval
```

Inspect the preview. The following command uses the signed-in school
Claude Code CLI and two online requests. Keep the first completed pair.

```sh
python3 -m scripts.paired_eval --live
```

Use the exact printed pair audit path with
`python3 -m scripts.score_pair reports/pair-TIMESTAMP.json` offline.
The scoreboard and per-case flags go to a separate score audit. Save
RUN_LOG.md and actual run reports. Stop if either call failed. Diagnose
the failure before a new attempt. Never replace prior attempts.

## Inspect the first pair offline

Keep the original live prediction and score terminal lines together in
`reports/paired-terminal.txt` with exactly one pair and one score audit
path. Run `python3 -m scripts.review_pair --open` to replay the saved
results and open an English HTML report. Omit `--open` on a headless
machine. This command makes no model calls. The original v2 result
remains primary. Two exploratory checks reuse the predictions with
the original draft and on cases whose verdict label stayed the same.
Keep the linked JSON audits alongside the page for source inspection.

## Honest run and deliberate failure tests

Read the saved English report under `reports/honest-*.md` alongside its
JSON audit. To reproduce it offline on the original committed evidence,
run `python3 -m scripts.honest_run`. No credentials or model calls are
needed. The command checks the stored score, injects faults in memory
and writes timestamped reports. It requires the original paired-terminal
capture, pair and score to match their committed copies. It checks Git
privacy patterns on tracked files and stops on mismatches. It cannot
establish that every semantic judgment is sound or replace human review.

## Commit IDs in the saved reports

Use the [publication history](docs/publication-history.md) to match the original local IDs to commits with a privacy-preserving email address.
