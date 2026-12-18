# Evidence boundary and supplemental protocol

This extension was developed after seeing the earlier reference and results.
Keep the original paired run and its reference sensitivity analysis intact.
This is a separate exploratory check on the same fictional cases. It cannot
measure general accuracy, causation or real user outcomes.

## Trace a number

| Fields | Boundary | Origin and check |
|---|---|---|
| Study title, source and participant IDs, question, answer, finding, claimed quote, proposal | your-input / record | Confirmed study embedded under `study`. Compare with Study JSON and its canonical SHA-256 |
| Time, command, code hashes, study hash, result hash, CLI flags and reported names | local-evidence | `insight.save`, `files`, `digest` and the signed-in CLI envelope. Names are reported by the service. A hash cannot identify a person |
| Count checked, expected links, matching and missing IDs, distinct speakers, thresholds and quote status | script-output | `insight_rules.assemble`, `citation_checker` and `full_scan.scan`. Count distinct speaker IDs and inspect one relation per source per finding |
| Local support, counter, context, omitted condition, topic, recommended action and verdict | script-output | Limited English and Chinese expressions in `insight_rules.py`. Read the sentence to test the interpretation |
| Model relations, draft decision, proposed excerpts, edits, views and risks | model-inference | Exact validated reply under `log.raw_model_text` or the trial record. Inspect the prompt and every source. Proposed text can be wrong |
| Accepted or rejected excerpt IDs, combined verdict, proposed design status | script-output / your-input | Python checks speaker, exact excerpt and link. Compare statuses to the design mapping. Unspecified stays unknown |
| Impact and usability task | model-inference / script-output | Suggestions and templates. No observed behavioral data |
| Notes, dispositions, personal edits, reviewed count | your-input / script-output | Exported separately by the report. Count non-open decisions. No signature is generated |
| Reference agreements, misses, coverage of omission cues, changes across trials | script-output | `insight_eval.measure` and `compare` join outputs to `reference_version.verify` only after collection. Each denominator and case is stored |
| Privacy screen, controls, tests and simulation | local-evidence / script-output | `workbench-check-*.json` holds hashes of screened inputs, actual test stderr and links to replayed outputs. The consent and subject matter remain human responsibilities |
| Actual user impact, first-person intent outside the interview, independent gold, external benchmarks | missing | Unmeasured. No external results are used |

The saved-study comparison uses `scripts/review_pair.py` on the pair and
score in `reports/paired-terminal.txt`. Its reference rationale and source
links are historical, AI-assisted reference material. They enter the replay
display only. The old Validator verdict was computed from Claude's relations
and the original aggregator. The new rule cues and guard are reported
separately. The comparison table replays the original scores.

The CLI receives only the system prompt and allowlisted synthetic
questions, answers, finding IDs, findings and citations. Keep decisions,
reference labels, scoring rules, design inputs, old output, private data
and signatures outside the request. Local controls test the speaker guard
and missing rows before producing a review. The limited pattern screen
does not certify anonymity. In the full repository use the separate Git
history gate and manually inspect staged files.

## Imported studies

The supplied documents and any edits are researcher inputs. Text conversion
reads Word body paragraphs and PDF text layers. CSV row and text line locators
refer to converted text. They can differ from page numbers. Local candidate
findings come from sentence and list boundaries. If a fictional report was
sent for extraction, Claude selected the proposed passages. Selections must
exist verbatim and in order. This check cannot guarantee completeness.
The study stores confirmed answers and findings, their locators and original
finding passages. Keep the source documents separately for a full comparison.

`study_match.Finder` ranks up to five passages by shared terms, weighted
by term rarity and answer length. The rank is a reading aid. Semantic labels
come from wording rules or the separately selected model. Coverage counts
pairs of **confirmed rows**, so verify the parser before confirming. Local
matching is English-first with limited Chinese declarations, attribution
and group expressions. Manual inspection matters for indirect claims,
paraphrases, overlapping time periods and unfamiliar terms.

Researcher labels on sources, notes and suggested rewrites are entered
by the user. They cannot change machine judgments. A saved workspace binds
the confirmed study and computed rows to a source manifest. Open workspace
accepts this build and the exact preceding import release. The latter
requires matching processing modules. Both paths recompute the rows and
validate reviewer link IDs. CLI verification requires a matching manifest.
User notes remain editable. Hashes check consistency. They cannot
authenticate the reviewer.

Inside the app, browser history contains a per-tab key and a numeric index.
The tab keeps the answers, draft, review, filters and navigation state in
memory. A full workspace export includes the confirmed study, computed
review and human notes. Raw import files and page positions stay out of
the export. Use the original documents to check the conversion again.

The default browser session accepts authorized de-identified studies for
local use only. It makes no model requests and writes no automatic project
files. Explicit export can include identifiable content. Store exports
privately. All demonstrations and tests use fictional material. The earlier
attestation covers the original synthetic experiment alone. For historical
audits, check out their matching code version. Old reports are preserved.

## Decisions

Quote matching permits surrounding quote marks and layout whitespace
variation. It retains case and punctuation. A source, speaker or wording
error stays visible even if a broader preference is plausible. The local
checker recognizes a narrow set of literal statements, speaker and pronoun
changes, quantified preferences, selected explicit conflicts, conditions
and incomplete lists. It reads every supplied answer. No sufficient support
and no explicit counterevidence yields insufficient evidence. Both sides
are retained when they conflict. An explicit exception can disprove a
universal claim. Count speakers once for a majority. Do not treat an
uncited person as an opponent. Compare the result against the original
passages, especially for paraphrases, unstated intent and nested conditions.

## Evaluation

`python3 -m scripts.insight_eval` uses the hash-checked frozen inputs
with local rules. For T11 score the presence of each expected source and
topic in a view and excerpt. Verify the speaker, text and meaning by hand.
The measure is a cue-recovery proxy. It does not penalize every false
positive. The probe field lists the synthetic, deliberately corrupted
T05 relation separately. It never changes the score.

Optional, only after authorizing six synthetic batches, run
`python3 -m scripts.insight_eval --live`. The order is AB, BA, AB.
Each A call returns direct verdict and citation labels. Each B call
returns those fields, full relations, omissions and suggested edits.
C applies the Python guard and wording cues to the same B response.
Thus there are three comparisons and six calls, with no third model
call per repetition. A does not request omitted perspectives. Its
omission measure is unavailable. B is raw and C verifies excerpts. A and
B differ in task and format. The checks cannot isolate a causal effect.
Record the first complete series. A failure stops the series without a
partial score. Review quota before any new attempt.

For each run count verdict matches out of 12 and quote statuses out of
the 4 quoted cases. B, C and the offline screen also report T11 cues out
of 3. The three targets are at least 10 verdict matches, all 4 quote
statuses, and all 3 cues where measured. Display misses and verdict
variation by case. Mixed results stay in the denominator. Report model
differences if present. Keep all earlier data and the primary v2 score
unchanged. Never count mock test responses as live observations.


## Limitations found while testing

A negation outside a matched substring can reverse its meaning. The
same-sentence cue is a reason to read the answer. It can flag unrelated
negation or miss a qualifier across sentences. For a literal attribution
the guard checks a narrowly recognized quoted form. A formally complete
model response can still give a wrong relation for an inference. Do not
infer meaning, willingness to pay or future behavior from mere proximity.

An incomplete response halts a run. Coverage counts the supplied source
IDs. A missing interview that was never supplied cannot be detected.
The full offline comparison uses already seen examples. The two missed
group claims and the three target cues are inspectable in the supplement
audit. The earlier signed review does not cover this extension.
