"""Run the four checks together on the Tonightly development interviews."""

import argparse
import json
import webbrowser
from pathlib import Path

from scripts import design_probe, scope_probe, viewpoint_probe
from scripts.pilot import load_pilot, record_run


TEMPLATE = Path(__file__).with_name("review.html")
INPUTS = [viewpoint_probe.EXAMPLES, design_probe.DESIGNS]
FILES = [
    Path(__file__), Path(scope_probe.__file__), Path(viewpoint_probe.__file__),
    Path(design_probe.__file__), TEMPLATE, *INPUTS,
]


def validate(data, examples, plan):
    """Review every draft against the same question and the same design options."""
    if data.get("data_type") != "synthetic" or data.get("dataset_id") != "tonightly_pilot_dev":
        raise ValueError("Expected the synthetic Tonightly pilot")
    question_id = examples["question_id"]
    question = data["questions"][question_id]
    index = viewpoint_probe.question_index(data, question_id)
    pilot = viewpoint_probe.run_pilot(data, examples)
    drafts = {}
    for case in pilot["cases"]:
        draft_id = case["id"]
        finding = case["summary"]
        if not isinstance(draft_id, str) or not draft_id.strip():
            raise ValueError("Draft IDs must be text")
        if not isinstance(finding, str) or not finding.strip():
            raise ValueError("Each draft needs a finding")
        # run_pilot already checked each quote against its precise source ID.
        scope = scope_probe.check_scope(index, finding, case["citations"])
        if scope["verified_speakers"] != case["cited_participants"]:
            raise ValueError("Speaker coverage disagrees across checks")
        drafts[draft_id] = {**scope, "views": case["single_speaker_checks"]}

    if set(plan["draft_ids"]) - drafts.keys():
        raise ValueError("The design plan references an unknown draft")
    if not plan["draft_ids"] or len(set(plan["draft_ids"])) != len(plan["draft_ids"]):
        raise ValueError("The design plan needs distinct draft IDs")
    # The design-only demo uses a subset. Here the comparison covers all drafts.
    review = design_probe.compare_reviewed(index, pilot, {**plan, "draft_ids": list(drafts)})
    return {
        "status": "human_review_required",
        "dataset_id": pilot["dataset_id"],
        "question": question,
        "question_id": question_id,
        "sources": index,
        "anchors": pilot["anchors"],
        "drafts": drafts,
        "proposals": review["proposals"],
        "topics": review["topics"],
        "comparisons": review["comparisons"],
        "label_origin": review["label_origin"],
        "design_origin": review["design_origin"],
        "impact_status": review["impact_status"],
    }


def render_report(audit, audit_name):
    # Embed data as inert JSON. A quote containing </script> must stay text.
    payload = json.dumps(audit, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
    template = TEMPLATE.read_text(encoding="utf-8")
    return template.replace("{{AUDIT_FILE}}", audit_name).replace("{{AUDIT_DATA}}", payload)


def summary(audit):
    lines = ["Tonightly | Synthetic development data | Human review required"]
    for name, draft in audit["drafts"].items():
        speakers = len(draft["verified_speakers"])
        views = draft["views"]
        linked = sum(view["excerpt_found"] for view in views)
        lines.append(
            f"{name:10} | speakers {speakers}/{len(draft['participants'])} "
            f"| excerpts {linked}/{len(views)} | {draft['scope']}"
        )
    first_draft = next(iter(audit["drafts"]))
    for row in audit["comparisons"]:
        if row["draft"] == first_draft:
            missing = ", ".join(row["missing_features"]) or "-"
            unknown = ", ".join(row["unspecified_features"]) or "-"
            lines.append(f"Design {row['proposal']} | missing: {missing} | unknown: {unknown}")
    lines.append("Check meaning against the interviews. Design impacts are hypotheses.")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open", action="store_true", help="Open the local review in a browser")
    parser.add_argument("--full-scan", action="store_true",
                        help="Check all turns in the synthetic reminder scenarios")
    args = parser.parse_args()
    if args.full_scan:
        from scripts.full_scan import run
        return run(args.open)
    command = "python3 -m scripts.validate" + (" --open" if args.open else "")
    title = "Integrated Tonightly pilot review"
    step = "load synthetic pilot"
    try:
        data = load_pilot()
        step = "read drafts and proposals"
        examples, plan = [json.loads(path.read_text(encoding="utf-8")) for path in INPUTS]
        step = "verify evidence and compare proposals"
        audit = validate(data, examples, plan)
        lines = summary(audit)
        step = "check the review template"
        template = TEMPLATE.read_text(encoding="utf-8")
        if any(template.count(marker) != 1 for marker in ("{{AUDIT_FILE}}", "{{AUDIT_DATA}}")):
            raise ValueError("Review template needs one audit link and one data block")
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        # Input values can be private. Log a diagnostic without copying rejected text.
        reason = f"Stopped at {step} ({type(error).__name__}). Check the development files."
        record_run("review", command, title, FILES, {"status": "stopped", "reason": reason}, [reason])
        return 1
    report = record_run("review", command, title, FILES, audit, lines, render_html=render_report)
    if args.open:
        webbrowser.open(report.with_suffix(".html").as_uri())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
