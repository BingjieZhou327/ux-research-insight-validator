# Frictional Log

## 2026-12-17 — Project baseline inspection

### Starting point
I resumed the UX Research Insight Validator project
developed during the earlier project milestone.

### What I checked
I inspected the existing Python implementation,
development transcripts, and unit tests.

### Friction encountered
The existing project directory was not initialized
as a Git repository. This meant that earlier
development history was not available through Git.

### Decision
I decided to preserve the existing implementation
as the baseline and track subsequent changes
through version control.

### Evidence
Command: python3 -m unittest discover -s tests -v

Result: 10 tests passed.

### Limitation
Passing these unit tests only establishes that
the tested citation-checking behaviors work.
The full evaluation dataset has not yet been assessed.

## 2026-12-17 — Same quote, different claims

### Observation
The pilot matched P01's quote in both a statement about P01 and a claim about
all participants. Only P01 had a verified citation. The coverage check flagged
P02 through P05 for review. P03's answer in D-P03-Q1 also shows why reviewing
the actual wording matters. P03 prefers to browse independently.

### Break attempt and decision
Holding the quote and speaker fixed, changing "All participants" to
"Every participant" bypassed the first rule. The regression test
`test_every_participant_triggers_review` checks for the same review decision
under both wordings. The revised rule recognizes these two openings. Tests
also check negation, repeated speakers and citations assigned to the wrong
participant. ChatGPT helped write the probe, tests and fix, and reproduced
the missed wording on a copy of the development project.

### Evidence and limit
Run `python3 -m unittest discover -s tests -v` with the same tests on each
version of the probe. The comparison logs are `reports/scope-before.txt`
and `reports/scope-after.txt`. Local test paths are shortened for privacy.
`python3 -m scripts.scope_probe` records the cases and file hashes in the
audit linked from `RUN_LOG.md`.

The rule checks whose words are cited. A participant may be quoted while
disagreeing with the finding. A reviewer still needs to read the answers.
Other phrasings and claims about subgroups need separate review.

## 2026-12-17 — A speaker can be cited while a condition disappears

### Question and experiment
Can a quote still match its source after a condition is cut away? In the
synthetic Q1 pilot, the clipped draft ends P04's quote at "personalized
recommendations". The restored draft includes "if I could control my privacy
settings". Compare both drafts with the same speaker count, then check
whether each linked excerpt retains the words selected for its theme.

### Decision and provenance
For this pilot, the review list covers topics assigned to exactly one
distinct speaker within Q1. Repeating a quote cannot add a speaker.
ChatGPT proposed the topic codes, selected the excerpts and helped create
the three synthetic drafts, implementation and tests. These codes still
need human review. The pilot measures citation coverage under those codes.

### Evidence and limitations
Run `python3 -m scripts.viewpoint_probe`. The audit linked from `RUN_LOG.md`
records the excerpts, draft citations, source IDs and file hashes.
`python3 -m unittest discover -s tests -v` includes a deliberately reversed
summary with intact citations. The check leaves its meaning unevaluated.
A paraphrase may preserve a point even when the exact excerpt is missing.
The reviewer should read the summary alongside the original response.

## 2026-12-17 — A corrected quote can still leave a design question open

### Decision
P04 would consider recommendations only with control over privacy settings
(`D-P04-Q1`). To check whether a design review confuses a repaired citation
with a product change, this experiment varies the draft and the proposed
feature independently. Both designs include browsing and a budget filter.
Only proposal B specifies privacy controls as present.

### Check and failure path
Run `python3 -m scripts.design_probe` on the synthetic pilot. The audit linked
in `RUN_LOG.md` records the four combinations. Restoring P04's words should
clear the citation gap for both proposals. The feature gap should remain
for A. An omitted or null feature requires clarification. An invalid quote
or a mismatch between the topic codes and design rules stops the comparison.

### Human judgment
ChatGPT proposed the fictional options, review rules and usability tasks
and helped implement and test the comparison. A reviewer needs to check the
rules against the original answers. Whether participants can actually use
the controls requires a prototype and a usability test.

## 2026-12-17 — Reading a claim, its citations and a design together

### Friction
Separate probe outputs made it easy to lose track of which draft the design
review used. Both versions of P04's quote matched the source, so counting
speakers alone hid the missing condition.

### Decision and evidence
The integrated review uses one set of interview records for all four checks.
It keeps citation counts, excerpt counts and design gaps separate. Switch
from Clipped to Restored while keeping proposal A selected. The passage
changes and the feature gap remains. The JSON linked in the page records
the inputs, their hashes and the comparisons for that run.

### Break attempt and limits
The integration test changes the speaker on an otherwise correct quote in
a temporary copy. The expected result is a stopped audit and no HTML review.
Run `python3 -m unittest discover -s tests -v` to repeat it. ChatGPT helped
implement the page, the tests and both guides and checked them on a project
copy. Local review runs are recorded separately in `RUN_LOG.md`. The draft
themes and the proposed design impacts still need human review.

## 2026-12-17 — Finish checking the transcript before reporting

### Feedback and decision
The student reviewing the prototype questioned why a researcher would ever
choose to stop with an unchecked answer. The earlier demo placed an unfinished
scan beside completed findings. The revised workflow checks every supplied
answer without a continue prompt. Only completed comparisons appear as tabs.

### Break attempt
The last answer can contradict earlier support. The regression test visits
all turns and requires both source IDs in that case. A second test removes
the last answer in a temporary copy. The command must identify the missing
answer, record a stopped audit and produce no partial report.
Reproduce with `python3 -m unittest discover -s tests -v` and
`python3 -m scripts.validate --full-scan`. Check the actual run in
`RUN_LOG.md` and the printed audit.

### Limits and assistance
ChatGPT helped implement and test the change using independent fictional
reminder scenarios. Their meaning labels were supplied in advance. A full
pass cannot establish those labels are correct or detect interviews never
supplied. The formal benchmark and its review decisions remain separate.

## 2026-12-17 — Separate reading a turn from aggregating its label

The complete-scan demo deliberately uses supplied relations. It can show
that a last answer changes a decision, but it cannot establish that a
model would identify that answer. Sending the whole example file would
reveal both its labels and descriptive scenario names.

The new probe extracts only the claim, participant and answer texts. It
assigns a distinct token to each occurrence because different fictional
interviews reuse source IDs. The offline tests change the hidden annotations,
remove a prediction, inject a duplicate and return the same relation for
every row. The model route must never fill a gap from an expected label.

ChatGPT helped implement the probe and test the interface with simulated
CLI responses. The optional live command records its own outcome in RUN_LOG.md.
A preview, test double or failed call provides no evidence of live model
performance. Both evidence scopes use the same predictions. The formal
review records and evaluation set are unchanged.

## 2026-12-17 — Separate what a person said from what they wanted

The first live development attempt stopped when the CLI was unavailable.
After installation and school sign-in, the live batch completed. Compare
the semantic audits in RUN_LOG.md. The same response was aggregated twice,
so changing the evidence included in the summary cannot measure accuracy gain.

The student flagged two draft cases. A misattributed quotation could make
a researcher believe that the speaker opposed a preference they actually
expressed. A second case exposed a different ambiguity. A researcher may
find the words verbatim and still find no evidence for a further inference
in any of the speaker's answers.

The follow-up form displayed AI suggestions. The student proposed separate
citation and claim judgments. ChatGPT prepared the accompanying rationale,
source relationships and checks. The candidate keeps the original draft
and the revision side by side. A file digest identifies the private record
used to prepare it. It cannot establish independent review or correctness.
This step does not freeze the benchmark or run the model on it.

## 2026-12-17 — Keep a scoring version separate from the proposal

A file check can pass even when a future scorer accidentally reads only
the old draft. The proposed safeguard checks both the source files and the
assembled rows. The scoring entry point also requires the matching version
manifest. The original draft and revision history stay intact.

ChatGPT helped write the version checks and disposable-directory tests.
They try changing a source, substituting a lock and supplying a different
digest. These are integrity checks. A student decision and the matching
run log are needed to document which version was selected.

## 2026-12-17 — Define the comparison before the live evaluation

The development demonstration reused one set of predictions. It could
show sensitivity to evidence coverage but could not compare two methods.
The new plan calls Claude separately with identical data. The validator
uses the existing citation checker and complete-scan aggregator. A strict
contract could reject useful but incomplete output. Keep that failure
visible and never supply a missing relation from the reference.

ChatGPT assisted with the protocol, code and offline test doubles. Break
tests remove the last answer, duplicate a source ID and change a saved
prediction. A complete response can still contain a mistaken judgment.
Only the live pair and offline score audits can establish observed counts.

## 2026-12-17 — How much did the reference decision matter?

The first live comparison singled out T05 as the only verdict gain.
Its reference verdict had changed before inference. Both methods matched
the quotation status, so the observed gap cannot be credited to finding
the right speaker alone. The direct method did not return an explanation.

After seeing this result, a separate offline analysis was added with
ChatGPT assistance. It replays the existing pair against the original
draft and checks agreement on unchanged verdicts. These checks explore
sensitivity to a judgment call. They leave the frozen primary score,
model replies, prompts and original comparison plan untouched. They
supply no independent replication or evidence of general superiority.

## 2026-12-17 — What the parser can miss

The saved comparison replayed in the opposite order under the draft
reference. On unchanged verdicts, both workflows tied. This limits the
claim to agreement with the chosen rubric. It also raises a separate
question about whether the software can catch a bad semantic relation.

ChatGPT helped prepare three offline fault injections. The first removes
a required answer relation. The second changes a saved decision. The third
keeps all IDs valid but deliberately treats another speaker's words as
support for a verbatim attribution. The procedure leaves the live record
intact. Read the honest-run audit for the observed behavior. No resulting
simulation is a model error observed in the original comparison.

## 2026-12-17 — Distinguish a complete response from a credible interpretation

The recorded T05 injection kept every source ID and changed one relation.
The software returned supported together with wrong_participant. That
combination came from a controlled mutation, separate from the original
model reply. Reviewing the source and its speaker remains a human task.

ChatGPT helped draft the data boundary table and the offline privacy and
consistency checks. The checks compare the staged files with the working
copies and replay the original comparison. They cannot establish that a
human reviewed the claims. Signature fields are reserved for the student.
