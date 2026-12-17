# Insight Validator — Step 4 citation-checker starter

Prototype only. Uses the five fictional development/pilot answers, not the formal evaluation set. No API, external packages, credentials or LLM required. Python 3. Run from this directory:

```sh
python3 citation_checker.py
python3 -m unittest discover -s tests -v
```

`check_citation` searches supplied answer turns for the exact contiguous quote after normalizing layout whitespace and outer quotation marks. It preserves punctuation and case, and distinguishes exact_match, wrong_participant and not_found. Invalid IDs and empty quotes are input errors; a finding with no claimed citations is handled as not_applicable in the future orchestrator. `check_generated_evidence` checks source ID, participant ID and quote together. It does not establish semantic entailment or guarantee a sentence is true outside the supplied dataset. No semantic verdict or formal evaluation has been produced.

Next: add schema enforcement, semantic audit, orchestration, reporting, and a separate evaluation runner. Do not use the evaluation reference labels as model input or tune on the evaluation dataset.
