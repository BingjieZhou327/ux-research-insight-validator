# UX Research Insight Validator

## Purpose

Can a correct quote lead a UX researcher to the wrong conclusion? This
project checks whether a finding preserves the speaker's words, the scope
of the claim and conditions that could change a design decision. It uses
fictional Tonightly interviews. A researcher reviews the meaning of each claim.

## Install

Use Git and Python 3.10 or later. The offline checks use only the Python
standard library. No packages, model login or API key are needed. From a
directory where you want a new checkout, run the following commands.
Keep the full Git history so that the evidence check can inspect it.

```sh
git clone --branch contrib/bingjie-z-insight-validator https://github.com/BingjieZhou327/ux-research-insight-validator.git
cd ux-research-insight-validator
python3 --version
```

The branch above contains the full submission for [PR #1](https://github.com/BingjieZhou327/ux-research-insight-validator/pull/1).
While the PR is open, the default branch contains the earlier prototype.

## Usage

Run the tests and evidence check first in the clean checkout. Then open
the pilot review and replay the saved comparison. The last three commands
append entries to `RUN_LOG.md` and write local reports. Use a fresh checkout
for a repeat release check so those outputs do not change its inputs.

```sh
python3 -m unittest discover -s tests -v
python3 -m scripts.evidence_gate
python3 -m scripts.validate
python3 -m scripts.review_pair
```

Stop if a command fails. Open each printed HTML review path in a browser.
In the pilot, keep proposal A selected and compare P04 in Clipped and
Restored. The draft regains P04's privacy condition while the feature gap
remains. In the paired review, inspect T05 and the two speakers' own words.

## Validation and design decisions

The citation check matches wording to a speaker. A separate check asks whether the
interview supports the inference. Combining the two would obscure T05,
where the right attribution and the intended preference are different questions.

In [one paired run](reports/paired-terminal.txt) on synthetic data, direct
Claude agreed with the frozen reference on 11 of 12 verdicts and the
Validator on 12 of 12. Both matched all four quotation statuses. Changing
to the earlier reference reversed the ordering. On the 11 cases whose
verdict labels stayed the same, both matched every verdict. This comparison
does not establish a general accuracy advantage. The [failure experiment](reports/honest-20261217T220423707993Z.md)
shows how a complete response can still misinterpret a speaker.

## AI use

ChatGPT assisted with implementation, synthetic examples, tests and
documentation. Claude Code supplied the live comparison judgments. The
student reviewed the AI-assisted reference decisions before freezing v2.
Only the optional live workflows need a network connection and a signed-in
Claude Code CLI. Keep references and review notes outside the model inputs.

## License

See the [reuse notice](LICENSE). No open-source license has been selected.

## Evidence for the first paired run

Read the [verified-data attestation](VERIFIED_DATA.md), [recorded terminal output](reports/paired-terminal.txt)
and [run log](RUN_LOG.md). The reference decision for T05 changes the
ordering. Inspect the sensitivity report before interpreting the comparison.

## Pilot review details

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
