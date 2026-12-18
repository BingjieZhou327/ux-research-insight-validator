# Verified-data attestation | UX Research Insight Validator

**Scope** · Tonightly synthetic interviews, reviewed reference v2, first completed paired run

The two methods found the same speaker error. Their only verdict difference
was T05. The direct method selected `contradicted`. The Validator selected
`insufficient_evidence`. The frozen rule reserves contradiction for an
explicit conflict in the underlying preference. P01 wanted to see the full
cost. P05 supplied the exact phrase about fees.

| Reference used for verdict agreement | Direct Claude | Validator | Role |
|---|---:|---:|---|
| Frozen v2 | 11/12 | 12/12 | Primary, fixed before inference |
| Original draft | 12/12 | 11/12 | Exploratory replay of the same predictions |
| Cases with unchanged verdicts | 11/11 | 11/11 | Exploratory subset excluding T05 |

Both methods matched all four quoted cases on citation status. The ordering
reverses under the draft reference. These observations describe one paired
run. They do not establish a general accuracy advantage, the cause of the
different judgments or how real researchers would interpret the output.

**Where to verify** · The [terminal capture](reports/paired-terminal.txt)
identifies the exact prediction and score files. The companion
[run log](RUN_LOG.md) identifies the sensitivity, fault-injection and
gate audits. In the latest successful `reports/gate-*.json`, compare
`evidence.views` and `evidence.summary` with the table. The audit's
`sha256` keys name the Markdown report, JSON records and code it checked.
The following sources are relative to this repository.

## Give to AI / keep for yourself

The paired requests use the same serialized answers and findings. Send
only the explicitly selected fictional fields and task instructions.
Keep scoring references, revisions, reviewer exports, prior replies, audit
files and Git data outside both prompts. Neither live request has access to
project tools. The CLI provider handles account authentication separately.
The development reminder probe uses an independent example set. Never pass
private review notes or real interview recordings to either workflow.

| Field or quantity | Boundary label | Evidence and interpretation | Model access |
|---|---|---|---|
| Dataset ID, synthetic marker, question IDs, participant and source IDs, questions, answer texts | record | `data/evaluation/inputs/transcripts.json` and separate development transcripts. IDs identify fictional records. | Only selected question text, participant ID, source ID and answer text for the pair |
| Case ID, finding, claimed quote, named speaker, empty citation lists | record | `data/evaluation/inputs/test_cases.json`. A claim is an item to test. | Yes, for the pair |
| Scenario, draft and proposal IDs, clip wording, proposed feature values | record | Development JSON, scope fixtures and report drafts. These describe constructed scenarios. | Local only |
| Pilot anchors, early theme codes, design assumptions, hypotheses, tasks, reminder annotations and original reference proposals | model-inference | AI-assisted development fixtures and `reference/ground_truth.json`. Example relations in the reminder demo are supplied in advance. | Local only |
| Reviewer decisions, revisions, chosen rubric, primary outcome and protocol | your-input | Student decisions summarized in `reference/revisions.json`, approval of v2 and `docs/comparison.md`. AI suggestions were visible. No independent second annotator. | Generic decision instructions only |
| Proposed English rationales, evidence links, issue flags and omitted perspectives | model-inference | AI-assisted reference material. The student selected verdict and citation pairs. Other fields do not count as independent human judgments. | Local only |
| Candidate and frozen file hashes, case mapping, counts of participants, answers, cases, retained and revised decisions | script-output | `check_review.py` and `reference_version.py` verify inputs, resolve the field changes and recompute the merged digest. The frozen manifest records 5 people, 15 answers, 12 cases, 10 retained and 2 revised. | Local only |
| System prompts, requested modes, order, CLI flags, protocol choices | your-input | Project settings with AI assistance. Exact instructions are in each arm's system prompt. Default sampling is provider-controlled. | Task instructions and CLI settings only |
| Neutral reminder tokens, source map, serialized requests, request hashes, case roster | script-output | `semantic_probe.py` and `paired_eval.py` build allowlisted inputs. Local source maps and digests stay out of the prompts. | Request payload only |
| Reported model names, CLI completion and authentication status | external-source | Provider CLI envelope. Only allowlisted model names and operational outcomes are kept. A reported name does not prove identical backend behavior. | No account fields in prompts |
| Terminal text, raw validated replies, file names, command strings, UTC run times, Git commit IDs, test counts, timings, failure traces | local-evidence | `RUN_LOG.md`, `reports/*tests.txt`, `reports/scope-before.txt`, `reports/scope-after.txt` and linked audits. Rejected output can be represented by a digest. | Local only |
| Direct verdict, direct quotation judgment and per-answer relations | model-inference | `arms.*.raw_model_text` and parsed reply fields. A valid source ID cannot verify the meaning assigned to the answer. | Returned by the model |
| Match status, source matches, claimed speaker matches, valid/reason, rule triggers and missing speakers | script-output | `citation_checker.py` and `scripts/scope_probe.py`. Exact contiguous wording after layout and delimiter normalization. No claim about intent. | Local only |
| Verified and cited speakers, excerpt retention, single-speaker flags, missing excerpts, proposal features, unspecified features and manual-review flags | script-output | `viewpoint_probe.py`, `design_probe.py`, `validate.py`. Recount unique speakers and matched anchors in each draft. Impact remains hypothetical. | Local only |
| Per-turn roster, checked IDs, support and counter lists, full-scan status, cited-only comparison, validator verdict and quote status | script-output | `full_scan.py`, `semantic_probe.py`, `paired_eval.py`. Aggregation depends on supplied or model-inferred relations. The paired run requires 12 × 15 = 180 relation fields. | Local only |
| Match booleans, mixed count, verdict and joint counts, quoted subset, gains/losses and model-name comparison | script-output | `score_pair.py` checks every case against v2. The quoted denominator includes only findings with a direct quote. Joint agreement requires both fields including not_applicable for unquoted cases. | Local only |
| Changed verdict IDs, sensitivity views, denominators, net case differences and case cards | script-output | `review_pair.py` reuses the same responses. Subtract direct agreements from validator agreements. The unchanged subset excludes only changed verdict labels. | Local only |
| Deliberate removals, edited fields, injected relation and simulated result | script-output | `honest_run.py` mutates in-memory copies. Missing relations and edited decisions are blocked. Simulated support for P05's words can coexist with a wrong-speaker flag on T05. Never add a simulation to the live score. | Local only |
| Gate status, file and commit counts, distinct blobs, checked index, evidence links, replay status, hashes, model-call counts and failure stages | script-output | `evidence_gate.py` and `pilot.py`. Screen summary counts come from Git. Report hashes bind bytes. Human signature is never inferred. | Local only |
| Direct method's reasoning, provider internals, actual user intent, measured product impact, population accuracy and independent validation | missing | No records establish these. A reviewer must decide whether a finding is safe to use. | Unavailable |

## Release check

From the root of a full Git checkout, review changes and stage only the
intended files. Run `python3 -m scripts.evidence_gate` offline. Read the
latest output in `RUN_LOG.md` and its linked gate audit. Stop on failure.
Preserve the failure, investigate privately and repeat the check after a
correction. Do not publish a failed version or a private file.

The check screens the Git index, matching working files and file snapshots
reachable from HEAD for selected risk patterns. Its counts exclude its own
subsequent report and log entry. It does not inspect all other branches,
untracked files, Git author metadata or the identity of a reviewer. A
pattern scan can miss personal information. Inspect the actual staged diff
and the repository before sharing. Recheck changes before publication.

The consistency check replays saved responses against frozen v2, verifies
the saved score, checks the terminal capture and linked report hashes, and
repeats the fault injections on copies. This is a post-run audit. The
original live preflight checked the tracked files and frozen input hashes.
The later checks cannot retrospectively guarantee model behavior.

## Human review and signature

Complete this section personally only after inspecting the evidence.
An unsigned section means human review is pending. No software signs it.

- [ ] I checked the staged files and publication scope for private content.
- [ ] I traced the score, T05 and the sensitivity results to the saved records.
- [ ] I distinguished the simulated fault from the live model output and reviewed the limits above.

Reviewer signature or initials (your own entry) ____________________

Date ____________________    Reviewed gate audit filename ____________________
