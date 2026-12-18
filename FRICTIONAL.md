# Frictional Log

> After the initial Frictional scan, the student used ChatGPT to add the
> evidence links below. These retrospective notes use public commit IDs
> from the local Git history. The original entries and dates are preserved.
> See [the ID map](docs/publication-history.md) for earlier local IDs.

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

**Traceable process** (retrospective evidence link)

The initial snapshot preserves the pilot checker and its tests.

Commit: fdef9efe71 · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/fdef9efe71b55dd957d7460b4fe4278b686e1a25) · [citation_checker.py](citation_checker.py).
Inspect with `git show --stat fdef9efe71`.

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

**Traceable process** (retrospective evidence link)

The earlier failure is in [the before log](reports/scope-before.txt). The passing rerun includes the Every participant regression.

Commit: 689757905d · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/689757905d635e46db344c2b4b5cd1de94b797fa) · [reports/scope-after.txt](reports/scope-after.txt). [Run log](RUN_LOG.md).
Inspect with `git show --stat 689757905d`.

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

**Traceable process** (retrospective evidence link)

The probe compared P04's clipped and restored passages while keeping speaker coverage fixed.

Commit: c27a881ec7 · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/c27a881ec7f7057df653433265a32848fcfe09ba) · [reports/viewpoint-tests.txt](reports/viewpoint-tests.txt). [Run log](RUN_LOG.md).
Inspect with `git show --stat c27a881ec7`.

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

**Traceable process** (retrospective evidence link)

The comparison varied the quote and the design independently. Proposal A still lacked privacy controls after restoration.

Commit: a6801b1e73 · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/a6801b1e73a32d570b675fe9c44544e5fcfa606b) · [reports/design-tests.txt](reports/design-tests.txt). [Run log](RUN_LOG.md).
Inspect with `git show --stat a6801b1e73`.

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

**Traceable process** (retrospective evidence link)

The integration check exercised the draft and proposal together and rejected a changed speaker.

Commit: 74094f6e87 · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/74094f6e87c62f84fdb81bc1eaf151786573aea7) · [reports/review-tests.txt](reports/review-tests.txt). [Run log](RUN_LOG.md).
Inspect with `git show --stat 74094f6e87`.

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

**Traceable process** (retrospective evidence link)

The complete-scan tests included an omitted final answer and checked that no partial verdict was issued.

Commit: f6a7150495 · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/f6a715049587997a56e403ce1311d2576f028c41) · [reports/coverage-tests.txt](reports/coverage-tests.txt). [Run log](RUN_LOG.md).
Inspect with `git show --stat f6a7150495`.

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

**Traceable process** (retrospective evidence link)

The probe kept supplied annotations out of the model request. The first live attempt stopped because the Claude CLI was missing.

Commit: 199b768b4a · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/199b768b4a2f6b4495549068530ff6ce738e33b3) · [scripts/semantic_probe.py](scripts/semantic_probe.py). [Run log](RUN_LOG.md).
Inspect with `git show --stat 199b768b4a`.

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

**Traceable process** (retrospective evidence link)

T05 and T12 received separate citation and inference reviews. The revised candidate retained the earlier draft for comparison.

Commit: a3eb36d595 · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/a3eb36d5956dbe942b4fb333b738c17f468bc9a4) · [data/evaluation/reference/revisions.json](data/evaluation/reference/revisions.json). [Run log](RUN_LOG.md).
Inspect with `git show --stat a3eb36d595`.

## 2026-12-17 — Keep a scoring version separate from the proposal

A file check can pass even when a future scorer accidentally reads only
the old draft. The proposed safeguard checks both the source files and the
assembled rows. The scoring entry point also requires the matching version
manifest. The original draft and revision history stay intact.

ChatGPT helped write the version checks and disposable-directory tests.
They try changing a source, substituting a lock and supplying a different
digest. These are integrity checks. A student decision and the matching
run log are needed to document which version was selected.

**Traceable process** (retrospective evidence link)

The student approved v2. The freeze and verification runs recorded 10 retained decisions and two revisions before the comparison.

Commit: b467623ede · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/b467623ede83af206fb81fba684cef8b82eca871) · [data/evaluation/frozen-v2.json](data/evaluation/frozen-v2.json). [Run log](RUN_LOG.md).
Inspect with `git show --stat b467623ede`.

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

**Traceable process** (retrospective evidence link)

The protocol preceded inference. The [terminal capture](reports/paired-terminal.txt) records separate calls followed by offline scoring.

Commit: 199b768b4a · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/199b768b4a2f6b4495549068530ff6ce738e33b3) · [docs/comparison.md](docs/comparison.md). [Run log](RUN_LOG.md).
Inspect with `git show --stat 199b768b4a`.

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

**Traceable process** (retrospective evidence link)

Replaying the saved pair with the earlier reference reversed the ordering. Excluding T05 left both workflows at 11/11.

Commit: db0e4f0dcf · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/db0e4f0dcf9f8a2ff65d3f41a1967a67f3199c51) · [reports/sensitivity-20261217T215944256292Z.json](reports/sensitivity-20261217T215944256292Z.json). [Run log](RUN_LOG.md).
Inspect with `git show --stat db0e4f0dcf`.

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

**Traceable process** (retrospective evidence link)

The replay rejected the missing relation and the edited decision. The simulated wrong-speaker support still passed structural checks.

Commit: aca42c0a30 · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/aca42c0a301d8245074d54029194fc53382e74f0) · [reports/honest-20261217T220423707993Z.md](reports/honest-20261217T220423707993Z.md). [Run log](RUN_LOG.md).
Inspect with `git show --stat aca42c0a30`.

## 2026-12-17 — Distinguish a complete response from a credible interpretation

The recorded T05 injection kept every source ID and changed one relation.
The software returned supported together with wrong_participant. That
combination came from a controlled mutation, separate from the original
model reply. Reviewing the source and its speaker remains a human task.

ChatGPT helped draft the data boundary table and the offline privacy and
consistency checks. The checks compare the staged files with the working
copies and replay the original comparison. They cannot establish that a
human reviewed the claims. Signature fields are reserved for the student.

**Traceable process** (retrospective evidence link)

The release check replayed the comparison and screened tracked files. The student recorded the review separately in the signed statement.

Commit: 2e99932684 · [View change](https://github.com/BingjieZhou327/ux-research-insight-validator/commit/2e99932684f9d5222e5caad1739224ca326ea3f4) · [VERIFIED_DATA.md](VERIFIED_DATA.md). [Run log](RUN_LOG.md).
Inspect with `git show --stat 2e99932684`.

## 2026-12-18 — Turn the recorded comparison into a usable study review

### Attempts

The existing branch at `9b84080` could reproduce the pilot and the paired
run. Reviewing another study required changing fixtures or writing code.
The new workflow accepts synthetic answers, findings, quotes and a proposal
through one local editor. It keeps the saved experiment in a separate replay.

### Friction and response

A complete response can still link the wrong speaker. In a simulation,
E-P05-Q2 was deliberately labeled support for a verbatim P01 attribution.
The original aggregator returned supported alongside wrong_participant.
The new guard checks wording and speaker together before counting support.
The original model response remains untouched.

A broad negative-word rule could mistake P02's dislike of lengthy searches
for rejection of recommendations. The check now asks which preference
the words refer to. A separate regression for a clipped negative exposed an
initialization error. See [the selected failure lines](reports/workbench-regression.txt)
from `python3 -m unittest discover -s tests -v`. The fix initializes reviewer
notes first and restricts the warning to the sentence containing the quote.

### Human and AI contributions

The student set the requirements to check all supplied answers, separate
citation errors from opposition and keep unsupported claims uncertain.
ChatGPT implemented the local editor, evidence rules, tests, documentation
and replay in this extension. Claude's earlier recorded responses supply
the saved comparison. No new live responses are claimed here.

### Learning and uncertainty

Local rules missed the paraphrases in T01 and T07. The targeted omission
cues are useful prompts for reading the sources. They do not prove that
all underrepresented views were detected. Meaning and design impact still
need a person's judgment.

### Traceable process

Inspect `scripts/insight_rules.py`, `tests/test_insight.py`,
[the offline terminal record](reports/workbench-terminal.txt) and the
linked audits in `RUN_LOG.md`. Compare T05 with T12 in the saved study,
then repeat the speaker mutation independently of the original scores.

## 2026-12-18 — Bring a different study to the review

### Attempts

Starting inside Tonightly made the sample look like the only possible
input. Bingjie asked for a tool a researcher could use with a different
interview report. The new home separates an empty study, a fictional
demo and a saved workspace. A second fictional study about library room
reservations exercises the actual import path.

### Friction and response

A test with an unattributed quotation initially returned a supporting
answer because normalizing the quotation marks left the literal words.
The new check withholds attribution, keeps related passages available
for inspection and prompts for the speaker. A separate test checks that
editing the citation alone cannot rewrite the name in the original claim.

During a browser trial the printable brief's closing body tag also
matched the page assembly code. The mobile check exposed text from the
script in the page. The template now inserts the editor at the final
boundary. The launcher test checks for a single home page. Returning home,
restoring a selected source and a rewrite, switching to the separate demo
and importing another file were checked in a local WebKit session.

### Human and AI contributions

Bingjie identified the difference between a demonstration and a reusable
workflow, limited the product to UX interviews and called for a full check
before any verdict. ChatGPT implemented the import, review and export
changes and ran the checks with fictional materials. The existing signed
review covers the original experiment. No new attestation was issued.

### Learning and uncertainty

A complete matrix tells us which confirmed answers were examined. It
cannot establish that a PDF was read in the right order or that the
researcher caught every claim. A person can inspect the converted sources,
restore missing material and attach their own evidence without changing
machine outputs. Real research material stays in a local, de-identified
session. No new live performance claim follows from these tests.

### Traceable process

See the synthetic CSV and draft in `data/development/library/`, the
regressions in `tests/test_studio.py` and `tests/launch_smoke.py`.
Run `python3 tests/launch_smoke.py` to check file import, coverage,
private-session behavior and rejection of an edited computed verdict.
Then compare a proposed rewrite with the evidence it cites.


## 2026-12-18 · Moving back through a review

### Attempts

Bingjie noticed that the top bar changed between screens and there was
no visible way to return to the previous step. The Home action could
also clear an in-progress study.

### Friction and response

A researcher checking a source needs to revisit the transcript and then
return to the same finding. A shared header now handles site navigation.
Back follows the visit history. Edit and export actions stay with the study.
Changing the evidence disables the earlier result until the matching inputs
are restored or the revised study is checked.

### Human and AI contributions

Bingjie identified the navigation issue and requested familiar website
behavior. ChatGPT implemented the changes and ran the navigation tests
with fictional inputs.

### Learning and uncertainty

The browser checks exercise a set of paths through one tab. They cannot
establish how easily a new researcher will discover the controls. A full
workspace export is still necessary to resume private work after a reload.

### Traceable process

Run the suite including `tests/test_navigation.py` and follow the browser
steps in `docs/workbench/AGENTS.md`. Compare the notes and selected source
before and after a visit to Demo. Try changing an answer before returning
to Review. Check that the old verdict cannot be used for the new answer.
