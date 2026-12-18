"""Check which single-speaker themes have a linked excerpt in draft citations."""

import json
from collections import defaultdict
from pathlib import Path

from citation_checker import build_index, check_generated_evidence
from scripts.pilot import DATA, load_pilot, record_run


EXAMPLES = DATA.with_name("viewpoints.json")
COMMAND = "python3 -m scripts.viewpoint_probe"


def require_source(index, evidence):
    if not isinstance(evidence, dict):
        raise ValueError("Evidence must be a record")
    for key in ("participant_id", "source_id", "quote"):
        if not isinstance(evidence.get(key), str) or not evidence[key].strip():
            raise ValueError(f"Missing or invalid {key}")
    result = check_generated_evidence(index, evidence)
    if not result["valid"]:
        raise ValueError(f"{evidence['source_id']}: {result['reason']}")


def group_views(index, anchors):
    """Count distinct speakers per proposed theme within one question."""
    if not index:
        raise ValueError("No responses for this question")
    sources = set()
    groups = defaultdict(list)
    for anchor in anchors:
        require_source(index, anchor)
        topic = anchor.get("topic")
        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("An excerpt needs a topic")
        groups[topic.strip()].append(anchor)
        sources.add(anchor["source_id"])
    if sources != set(index):
        raise ValueError("Incomplete coding: review every response before counting speakers")
    return groups


def review_citations(index, groups, citations):
    """Require an intact excerpt from its assigned speaker and source."""
    if not isinstance(citations, list):
        raise ValueError("Each draft needs a list of citations")
    speakers = {turn["participant_id"] for turn in index.values()}
    cited = set()
    excerpts = []
    for citation in citations:
        require_source(index, citation)
        speaker = citation["participant_id"]
        cited.add(speaker)
        # Search inside the submitted excerpt, so omitted words in the original
        # response cannot count toward coverage. Keep separate quotes separate.
        excerpts.append({
            citation["source_id"]: {"participant_id": speaker, "text": citation["quote"]}
        })

    checks = []
    for topic, anchors in groups.items():
        owners = {anchor["participant_id"] for anchor in anchors}
        if len(owners) != 1:
            continue
        speaker = next(iter(owners))
        found = any(
            check_generated_evidence(excerpt, anchor)["valid"]
            for anchor in anchors
            for excerpt in excerpts
        )
        checks.append({
            "topic": topic,
            "participant_id": speaker,
            "source_ids": sorted({anchor["source_id"] for anchor in anchors}),
            "speaker_cited": speaker in cited,
            "excerpt_found": found,
        })
    return {
        "participants": sorted(speakers),
        "cited_participants": sorted(cited),
        "single_speaker_checks": checks,
        "semantic_verdict": "not_evaluated",
    }


def question_index(data, question_id):
    sources = {
        turn["source_id"]
        for participant in data["participants"]
        for turn in participant["turns"]
        if turn["question_id"] == question_id
    }
    return {sid: row for sid, row in build_index(data).items() if sid in sources}


def run_pilot(data, examples):
    if data["dataset_id"] != examples["dataset_id"]:
        raise ValueError("Example and transcript datasets differ")
    if not examples.get("drafts"):
        raise ValueError("Supply at least one draft")
    index = question_index(data, examples["question_id"])
    groups = group_views(index, examples["anchors"])
    cases = []
    seen = set()
    for draft in examples["drafts"]:
        if not draft.get("id") or draft["id"] in seen:
            raise ValueError("Draft IDs must be unique and nonempty")
        seen.add(draft["id"])
        result = review_citations(index, groups, draft["citations"])
        cases.append({**draft, **result})
    return {
        "dataset_id": data["dataset_id"],
        "question_id": examples["question_id"],
        "label_origin": examples["label_origin"],
        "anchors": examples["anchors"],
        "cases": cases,
    }


def main():
    examples = json.loads(EXAMPLES.read_text(encoding="utf-8"))
    audit = run_pilot(load_pilot(), examples)
    lines = [audit["label_origin"]]
    for case in audit["cases"]:
        checks = case["single_speaker_checks"]
        linked = sum(check["excerpt_found"] for check in checks)
        coverage = f"{linked}/{len(checks)}" if checks else "n/a"
        lines.append(
            f"{case['id']}: speakers {len(case['cited_participants'])}/{len(case['participants'])}"
            f" | single-speaker excerpts {coverage}"
        )
        for check in checks:
            if not check["excerpt_found"]:
                reason = "speaker cited, excerpt missing" if check["speaker_cited"] else "speaker uncited"
                lines.append(f"  Review {check['participant_id']} {check['topic']} ({reason})")
    lines.append("Check the summary's meaning by hand. This probe only compares citations.")
    record_run(
        "viewpoints", COMMAND, "Single-speaker views in synthetic pilot citations",
        [Path(__file__), EXAMPLES], audit, lines,
    )


if __name__ == "__main__":
    main()
