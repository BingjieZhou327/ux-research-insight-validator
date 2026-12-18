# Paired comparison plan for frozen v2

**Question.** On these synthetic findings, how often does each workflow
agree with the reviewed reference on the claim and on quote provenance?
Record this protocol in Git before sending either request. A null result
or a decline is a result. Keep the first complete pair and all stopped
attempts. Do not rerun to select an outcome.

**Common conditions.** Two separate Claude Code calls under the current school
account, direct first. Each starts in a fresh empty directory with tools
disabled. Use the same serialized questions, answers, case IDs, findings and
claimed quotes, in order. Preserve both system prompts, CLI flags, reported
model names and validated raw replies. The service controls defaults and
sampling. The calls differ in instructions and response structure.
The model version may vary. If the same single model name is not reported
for both calls, present descriptive counts only.

**Direct.** Request one verdict and one citation status for each case.
**Validator.** Ask for a relation for every case and answer. The same
complete-scan logic as the development demo aggregates support, counter
and context. An all-context row yields insufficient evidence. Opposing
evidence on both sides produces mixed and requires human review. Check
claimed quote provenance in Python across all supplied turns. A complete
matrix verifies returned keys, without proving attention or understanding.
The pilot design and viewpoint checks are outside the scored task.

**Primary measure.** Count exact verdict agreements across every case,
including any mixed prediction. List paired gains and losses. A gain means
only the validator matched the reference. A loss means only direct matched.
**Secondary measures.** Count exact citation status agreements only on
cases with a direct quotation. Separately count matches on both fields
over all cases, including correct not_applicable for unquoted findings.
Keep a mixed response in all relevant denominators. A missing field,
invalid ID, failed call or changed input stops scoring for the entire pair.

**Evidence boundaries.** The version lock, original files and audit hashes
are local records. Exact matches, coverage counts and comparisons are
script outputs. Relations and direct predictions are model inferences.
The student reviewed AI-assisted reference judgments with suggestions
visible. Model sampling details may be unavailable. These related synthetic
cases were prepared within the project. One run cannot establish external
accuracy, an isolated causal effect, independent annotation or user impact.

**Operational checks.** The prediction process reads the frozen manifest
and two allowlisted input files. The privacy check scans tracked files
locally for risky paths and some credential patterns. It cannot identify
every secret or personal detail. Model prompts are constructed by explicit
field selection and exclude reference data, prior replies and local logs.
A rejected reply leaves its hash when possible, without publishing arbitrary
text. The offline scorer requires a complete audit, replays both responses,
checks code and input hashes, then reads the resolved frozen reference.
Hash checks establish consistency only. Inspect the actual run and sources.
