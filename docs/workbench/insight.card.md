# Reviewing a research finding

Use the workbench to examine a finding before incorporating it into a
design brief. It checks the confirmed contents of your interviews and draft report. A researcher
decides whether the interpretation and the proposed design are appropriate.

## Run from the project root

Python 3.10+ and a modern browser with JavaScript are sufficient offline.
No packages or sign-in are required for plain text, Markdown, CSV or DOCX. PDF needs a local reader. See the README for options.
The editor uses an ephemeral port on the loopback address. Leave the
terminal open during use. Press Control-C to stop.

| Command | What happens |
|---|---|
| `python3 -m scripts.insight_check` | Inspect selected files, exercise the controls, run the suite, produce and replay three reviews and the offline comparison |
| `python3 start.py` | Open the local home page with a new study, a separate demo and workspace restore |
| `python3 -m scripts.insight --open` | Write and open the default pilot as a self-contained report |
| `python3 -m scripts.insight --input data/development/insight_demo.json --open` | Treat a JSON file as a custom study. Keep output in the ignored folder |
| `python3 -m scripts.insight --benchmark` | Review the 12 frozen inputs without passing reference labels |
| `python3 -m scripts.insight_eval` | Compare local rules to frozen v2 and run the separate speaker simulation |
| `python3 -m scripts.insight --saved` | Validate the original capture and replay saved relations with new checks |
| `python3 tests/launch_smoke.py` | Start and stop a local server. Test import, replay, host restrictions, report creation and JSON verification |
| `node tests/insight_ui.cjs` | Optional Node 18+ logic test with stub controls. It does not check browser layout |

For a fictional live study choose **Edit study → Claude Code + checks**
and confirm the one batch. The command-line equivalent on the pilot is
`python3 -m scripts.insight --live --open`. Sign in to Claude Code first
and make the `claude` command available on PATH. The launcher also looks
in `~/.local/bin`. Live requests go to the provider over the internet and
use the signed-in account's allowance. No API key is required or read.
Verify the data and your account before authorizing a request.

## Check your own study

1. Open **New analysis**. Paste or drop one or several complete interviews. Add a separate report in the other panel. A report alone cannot establish what people said.
2. Use consistent pseudonymous IDs. Mark questions with `Q:` or `Interviewer:` and answers with `P01:` or another participant code. For unlabelled text, supply a single respondent ID and one answer per line per file. In a CSV use `participant_id,text` and optional `question,source_id`. Put each answer in its own row.
3. Review the converted text, particularly page breaks, tables, speaker labels, repeated codes, moderator lines and consent. Remove identifying details **before** import. A single file can contain up to 6 MiB and 400,000 decoded characters. Import at most 30 transcripts plus one report. The combined preview request must fit within 2 MB.
4. Use **Preview findings**. Compare the imported text with all proposed findings, citations and answers. A report can be prose or a list. Local extraction splits sentences and removes recognized headings. It can suggest non-findings and miss paraphrases. Edit, add or remove rows. A single answer can contain 12,000 characters, a question 500, a finding 1,200 and a quote 2,400.
5. Check the plan and choose **Confirm & analyze**. Local mode checks the entire confirmed set. Click source IDs. Look through All as well as Linked. **Your evidence** attaches a separate researcher judgment about a specific answer. Shared vocabulary only helps locate passages.
6. Finish each **Review**. To test an edit, preserve your current workspace first. Then use **Edit study** to run the revised claims. Changes to notes alone never rescore a finding.
7. Export a **Printable brief** with the selected evidence or **Markdown** with the complete ledger. To resume with one file use **Save full workspace** and then **Open workspace** from any app page. The app checks the current version and the preceding import release, then recomputes results. The command-line audit still requires matching code. Study JSON alone starts another analysis. Review JSON needs matching inputs and results. All exports may contain interview text.

**Back** follows your last visit. Browser Back and Forward work in the same
tab. You can also select any available step. Home keeps your study open.
Use Analysis to resume. Use Demo to look at an independent example.
Reopening a workspace starts at Review with the confirmed, editable inputs.
Its two steps are Findings and Review. The original upload files remain
on your computer. Opening a new analysis asks before replacing your study.

**Edit study** takes your own analysis back to the confirmed inputs.
After an edit, restore the previous version or run the checks again. The
saved comparison offers **Edit a copy** to keep its recorded results intact.
Use **…** beside **Export review** to load review notes or download the study
and audit JSON files.

For the bundled example, select `data/development/library/interviews.csv` and `data/development/library/report.md`. Check all 25 pairs and identify the exception in LIB-02. Check the condition in LIB-03 before interpreting the claim about paying extra.

Only if all material is fictional, select **Fictional** to enable local records and optional Claude Code. Extraction sends the report only, checks that every selection is a verbatim passage in order and returns it for editing. Review of the selected passages remains essential. The later evidence request uses only confirmed questions, answers, findings, quotations and IDs. Grant permission separately for each. Either part can run offline. The sample for the recorded comparison remains independent.

## Walk a Tonightly finding through review

Choose **Try Tonightly demo** from Home.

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

Use **Replay saved study** from the Tonightly demo for the original recorded
Claude run. In contrast, **12 test cases** in Edit study loads just the
inputs. The next run uses the selected engine. Replaying the original
requires its exact input and prediction files and never spends quota.

## Files and input

`Study JSON` exports the exact editable schema. Use only fictional data in the CLI and examples. The browser also accepts `data_type` set to `deidentified` for a local session.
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

The local server does not publish anything. The default de-identified session creates no automatic run files or logs. Close the tab only after exporting anything you need. Synthetic browser and custom study runs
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
| Interrupted run | Check the error message and any stopped synthetic audit. Do not treat the last successful report as a new one |

Only the reviewer can approve a handoff. No review option signs the
repository attestation. A negative search says nothing about opinions
outside these supplied records.
