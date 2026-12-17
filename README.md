# UX Research Insight Validator

## What it checks

The validator traces claims about event discovery to fictional Tonightly interviews. It checks who was cited, which selected passages survived editing and whether a proposed design addresses the conditions in those passages.

## Run the offline review

From the root of a fresh clone, use Python 3.10 or newer. The standard library is sufficient. The tests and review work offline without a model, credentials or package installation.

```sh
python3 -m unittest discover -s tests -v
python3 -m scripts.validate
```

Open the printed `Review` path in a browser with JavaScript enabled. On a desktop, `python3 -m scripts.validate --open` runs the same review and opens it for you. Each run writes a timestamped JSON audit under `reports/` and appends the command and output to `RUN_LOG.md`. Successful runs also save a matching HTML page. The page includes the full synthetic responses. Keep private data out of these inputs.

## How to check the results

Compare the **Clipped** and **Restored** drafts for P04. A baseline that only counts cited speakers gives 5/5 for both. The excerpt check gives 2/3 and 3/3 because only the latter quote retains the privacy condition from `D-P04-Q1`. Hold the draft fixed and switch A to B to see which proposal lists privacy controls. In **Universal**, P01 is the only cited speaker. The four others need citations before a reviewer can check whether everyone agreed.

These are controlled development examples. Trace each count to `drafts` and `sources` in the run's JSON. The integration tests also change one speaker ID and check that the run stops before producing a design review. The formal evaluation and independent human judgments are pending.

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
