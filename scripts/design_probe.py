"""Compare citation gaps with feature gaps in hypothetical product proposals."""

import json
from pathlib import Path

from citation_checker import build_index
from scripts import viewpoint_probe
from scripts.pilot import DATA, load_pilot, record_run


DESIGNS = DATA.with_name("designs.json")
COMMAND = "python3 -m scripts.design_probe"


def review_proposal(features, rules):
    """An unspecified feature needs clarification, even if the draft quotes everyone."""
    expected = {rule["feature"] for rule in rules.values()}
    if not isinstance(features, dict) or set(features) - expected:
        raise ValueError("Check the proposal for unknown feature names")
    missing = []
    unknown = []
    for feature in sorted(expected):
        value = features.get(feature)
        if value is None:
            unknown.append(feature)
        elif value is False:
            missing.append(feature)
        elif value is not True:
            raise ValueError(f"{feature} must be true, false or null")
    return {"missing_features": missing, "unspecified_features": unknown}


def compare_designs(data, examples, plan):
    # Recheck original quotes on every run. A previous report can be stale.
    pilot = viewpoint_probe.run_pilot(data, examples)
    return compare_reviewed(build_index(data), pilot, plan)


def compare_reviewed(index, pilot, plan):
    """Compare proposals using the verified excerpts from this run."""
    if any(plan[key] != pilot[key] for key in ("dataset_id", "question_id")):
        raise ValueError("Design plan and interview scope differ")
    by_id = {case["id"]: case for case in pilot["cases"]}
    selected = plan["draft_ids"]
    if not selected or len(set(selected)) != len(selected) or set(selected) - set(by_id):
        raise ValueError("Select distinct, known draft IDs")
    if not plan["proposals"]:
        raise ValueError("Supply at least one design proposal")

    checks = by_id[selected[0]]["single_speaker_checks"]
    rules = plan["rules"]
    if not checks or {check["topic"] for check in checks} != set(rules):
        raise ValueError("Review the design rules against the current single-speaker topics")

    topics = {}
    for check in checks:
        topic = check["topic"]
        topics[topic] = {
            "rule": rules[topic],
            "sources": {sid: index[sid] for sid in check["source_ids"]},
        }

    # A change to a citation cannot turn a missing feature into a present one.
    gaps = {
        name: review_proposal(features, rules)
        for name, features in plan["proposals"].items()
    }
    comparisons = []
    for draft_id in selected:
        missing = [
            item["topic"] for item in by_id[draft_id]["single_speaker_checks"]
            if not item["excerpt_found"]
        ]
        for name, feature_gaps in gaps.items():
            comparisons.append({
                "draft": draft_id,
                "proposal": name,
                "missing_excerpts": missing,
                **feature_gaps,
            })
    return {
        "dataset_id": pilot["dataset_id"],
        "question_id": pilot["question_id"],
        "scenario": plan["scenario"],
        "label_origin": pilot["label_origin"],
        "design_origin": plan["provenance"],
        "proposals": plan["proposals"],
        "topics": topics,
        "draft_checks": {key: by_id[key]["single_speaker_checks"] for key in selected},
        "comparisons": comparisons,
        "impact_status": "hypothesis_only",
        "human_review_required": True,
    }


def format_review(audit):
    lines = ["Synthetic pilot. " + audit["scenario"]]
    flagged = set()
    for row in audit["comparisons"]:
        excerpts = ", ".join(row["missing_excerpts"]) or "-"
        features = ", ".join(row["missing_features"]) or "-"
        unknown = ", ".join(row["unspecified_features"]) or "-"
        lines.append(
            f"{row['draft']:10} {row['proposal']} | Missing excerpt: {excerpts}"
            f" | Missing feature: {features} | Unknown: {unknown}"
        )
        flagged.update(row["missing_features"])
        flagged.update(row["unspecified_features"])
    for topic in audit["topics"].values():
        rule = topic["rule"]
        if rule["feature"] in flagged:
            for source_id, source in topic["sources"].items():
                lines.append(f"{source_id}: {source['text']}")
            feature = rule["feature"].replace("_", " ")
            lines.append(f"Hypothesis if the design omits {feature}: {rule['hypothesis']}")
            lines.append(f"Usability task: {rule['usability_task']}")
    lines.append("Human review required. Actual user impact is unmeasured.")
    return lines


def main():
    examples = json.loads(viewpoint_probe.EXAMPLES.read_text(encoding="utf-8"))
    plan = json.loads(DESIGNS.read_text(encoding="utf-8"))
    audit = compare_designs(load_pilot(), examples, plan)
    files = [Path(__file__), Path(viewpoint_probe.__file__), viewpoint_probe.EXAMPLES, DESIGNS]
    record_run(
        "design", COMMAND, "Compare proposed designs against pilot excerpts",
        files, audit, format_review(audit),
    )


if __name__ == "__main__":
    main()
