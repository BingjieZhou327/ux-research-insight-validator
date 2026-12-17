# UX Research Insight Validator

This offline prototype checks interview citations and flags gaps in the evidence for UX decisions. The examples use fictional Tonightly interviews. Run these commands from the project root with Python 3 and its standard library.

```sh
python3 citation_checker.py
python3 -m scripts.scope_probe
python3 -m scripts.viewpoint_probe
python3 -m scripts.design_probe
python3 -m unittest discover -s tests -v
```

The scope probe checks citation coverage for claims beginning with “All participants” or “Every participant.” The viewpoint probe looks for selected passages from themes assigned to one speaker. The design probe compares two summaries against two proposed designs. Each probe prints the audit path and appends its output to `RUN_LOG.md`.

To reproduce the design check, compare the `clipped` and `restored` rows for the same proposal. Then compare proposals A and B for the same draft. The privacy condition comes from `D-P04-Q1` in `data/development/transcripts.json`. The theme codes in `viewpoints.json` and the proposed features, risks and usability tasks in `designs.json` are AI-assisted examples awaiting review. A dash means that the rule flagged nothing in that column. A missing or null feature appears under `Unknown`. A researcher still needs to test the actual design.

`check_citation` searches supplied answer turns for the exact contiguous quote after normalizing layout whitespace and outer quotation marks. It preserves punctuation and case, and distinguishes exact_match, wrong_participant and not_found. Invalid IDs and empty quotes are input errors; a finding with no claimed citations is handled as not_applicable in the future orchestrator. `check_generated_evidence` checks source ID, participant ID and quote together. It does not establish semantic entailment or guarantee a sentence is true outside the supplied dataset. No semantic verdict or formal evaluation has been produced.

Next: add schema enforcement, semantic audit, orchestration, reporting, and a separate evaluation runner. Do not use the evaluation reference labels as model input or tune on the evaluation dataset.
