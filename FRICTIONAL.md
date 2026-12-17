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
