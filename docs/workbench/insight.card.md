# Reviewing a research finding

Use the workbench to examine a finding before incorporating it into a
design brief. It checks the supplied synthetic text only. A researcher
decides whether the interpretation and the proposed design are appropriate.

## Run from the project root

Python 3.10+ and a modern browser with JavaScript are sufficient offline.
No package installation, model credentials or network service is required.
The editor uses an ephemeral port on the loopback address. Leave the
terminal open during use. Press Control-C to stop.

| Command | What happens |
|---|---|
| `python3 -m scripts.insight_check` | Inspect selected files, exercise the controls, run the suite, produce and replay three reviews and the offline comparison |
| `python3 start.py` | Launch a local, editable review with five sample findings |
| `python3 -m scripts.insight --open` | Write and open the default pilot as a self-contained report |
| `python3 -m scripts.insight --input data/development/insight_demo.json --open` | Treat a JSON file as a custom study. Keep output in the ignored folder |
| `python3 -m scripts.insight --benchmark` | Review the 12 frozen inputs without passing reference labels |
| `python3 -m scripts.insight_eval` | Compare local rules to frozen v2 and run the separate speaker simulation |
| `python3 -m scripts.insight --saved` | Validate the original capture and replay saved relations with new checks |
| `python3 tests/launch_smoke.py` | Start and stop a local server. Test import, replay, host restrictions, report creation and JSON verification |
| `node tests/insight_ui.cjs` | Optional Node 18+ logic test with stub controls. It does not check browser layout |

For an authorized live study choose **Edit study → Claude Code + checks**
and confirm the one batch. The command-line equivalent on the pilot is
`python3 -m scripts.insight --live --open`. Sign in to Claude Code first
and make the `claude` command available on PATH. The launcher also looks
in `~/.local/bin`. Live requests go to the provider over the internet and
use the signed-in account's allowance. No API key is required or read.
Verify the data and your account before authorizing a request.

## Walk a finding through review

1. In F01 follow the counterevidence to P03. An exact P01 quote alone cannot speak for everyone.
2. In F02 click D-P04-Q1. Notice which words appeared after the excerpt.
3. In Design impact inspect the stated condition, proposed risk and task.
   Change the proposal in Edit study to compare a different design.
4. In Review choose a disposition and record the source behind any edit.
   Export Markdown to hand off, or save review JSON to resume on the same
   study and results. A review file never changes the underlying audit.
5. In Edit study choose Paste text, New study or Open JSON. Add answers, then findings,
   quotations if present, and proposal features. Run all checks once. Use
   the 12 test cases button for the separate frozen-input example.

For a quick custom study, open **Paste text** and enter these two fictional answers.

```text
Q: How do you prefer to use the guide?
P01: I want captions.
P02: I do not want captions.
```

In the second box, enter `All participants want captions.` on one line.
Preview the inputs, run offline and check both sources. Use one answer per
line. A line beginning with `Q:` supplies the question. Simple quoted
claims such as `P01 said, "I want captions."` create an editable quotation.
Check every parsed field before running. Other claim formats may need the
quotation added manually.

Use **Replay saved study** from the main screen for the original recorded
Claude run. In contrast, **12 test cases** in Edit study loads just the
inputs. The next run uses the selected engine. Replaying the original
requires its exact input and prediction files and never spends quota.

## Files and input

`Study JSON` exports the exact editable schema. Enter only fictional text.
A minimal example follows.

```json
{
  "data_type": "synthetic",
  "title": "Museum guide",
  "answers": [
    {"source_id": "S1", "participant_id": "R1",
     "text": "I would use audio guides only if I could use them offline."}
  ],
  "cases": [
    {"case_id": "K1", "finding": "R1 would use an audio guide.",
     "claimed_citations": [
       {"participant_id": "R1", "quote": "I would use audio guides", "source_id": "S1"}
     ]}
  ],
  "design": {"offline": "missing"}
}
```

IDs use letters, digits, dots, dashes or underscores and begin with a
letter or digit. Optional answer `question` supplies context. Optional
citation `source_id` narrows a link. The proposal maps feature keys to
`included`, `missing` or `unknown`. The editor lists available keys.
Submit 1–200 answers and 1–40 findings, up to 2,000 pairs and 750 KB.
Live mode accepts at most 250 pairs and 100 KB of prompt data. Split the
finding list if necessary. Keep every interview answer in each batch.

The local server does not publish anything. Browser and custom study runs
save an HTML report, JSON audit and local RUN_LOG under `data/private/insights`.
Other review commands write to `reports` and the root RUN_LOG. Live audits
contain the exact input and validated reply. Keep these and all exports
private until inspected. Browser review edits stay in memory until export.
A static report lets you review and export. Start the server to edit inputs.

## Failure modes and actions

| Failure | What to do |
|---|---|
| Drift | If a model, file digest or replay changes, preserve the old record and compare matching versions |
| Contract-violation | Missing answers, extra fields and duplicate IDs block results. Correct the source and rerun the complete study |
| Wrong speaker | Compare names at the original source. The wrong attribution can coexist with a similar preference |
| Clipped condition | Read the whole answer. Carry the condition into the rewrite or ask a follow-up |
| Unsupported inference | An authentic price quote alone cannot justify willingness to subscribe. Ask about the actual inference |
| Silent minority | Inspect every raw answer. Keyword screening can miss an unfamiliar topic and can flag irrelevant text |
| Semantic error | Complete model rows can misread intent. Check source, context, dissent and scope before applying any decision |
| Interrupted run | Check the newest stopped audit. Do not treat the last successful report as a new one |

Only the reviewer can approve a handoff. No review option signs the
repository attestation. A negative search says nothing about opinions
outside these supplied records.
