# Tonightly reference candidate v2

The fictional interviews and cases in `inputs/` retain the original draft
identifiers and bytes. `reference/ground_truth.json` is the original AI draft.
Apply the two field updates in `reference/revisions.json` by case ID to read
the candidate. The source draft's status fields describe its origin. The
candidate remains open for review. There is no frozen reference or score here.

The initial student review accepted ten cases and flagged two. A second form
showed AI suggestions alongside the sources. The student proposed the two
citation and claim pairs. ChatGPT drafted the English explanations and links.
Private notes remain outside Git. Hashes link the original exports to this
version without proving authorship. This is a single-reviewer, AI-assisted
exercise on synthetic examples from the same project, with no independent
blinding or demonstrated generalization to real research.

## Decision rules proposed before scoring

1. Check the quoted wording against the named speaker. A quote may match,
   match only a different speaker, be absent throughout, or be inapplicable
   when there is no direct quote. A speaker error alone says nothing about
   an opposing preference.
2. For each inference consider all supplied turns, including conditions and
   exceptions. Require support for every material part. A verbatim attribution
   needs matching wording. Similar wording may support a narrower paraphrase.
3. Reserve contradiction for explicit substantive counterevidence. If
   support is missing and there is no clear counterevidence, use insufficient
   evidence. Surface conflicting passages for human review if both occur.
   Never score a processing failure as a missing preference.
4. In the draft, a missing or misattributed quotation could by itself cause
   a contradiction. This revision separates that source error. P02's
   weekend-only condition still directly conflicts with a daily schedule.
   An accurate quotation about event cost cannot establish subscription intent.

## Reproduction and limits

The check records hashes and counts only. It does not decide the meaning of
the answers. Keep labels, notes, this protocol and audit outputs out of model
requests. After explicit approval of a specific version, bind its digest
before running comparisons. Use identical case and transcript inputs across
conditions, preserve responses and settings, then score separately. A new
holdout is needed to claim generalization after tuning on evaluation results.
