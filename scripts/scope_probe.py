"""Compare claim wording with a fixed citation on the synthetic Tonightly pilot."""

import re
from pathlib import Path

import citation_checker
from scripts.pilot import DATA as DATA
from scripts.pilot import load_pilot, record_run


COMMAND = "python3 -m scripts.scope_probe"


def check_scope(index, finding, citations):
    """Check coverage for claims beginning with All participants or Every participant."""
    participants = {row["participant_id"] for row in index.values()}
    if not participants:
        raise ValueError("Cannot assess coverage without participants")

    checks = []
    cited = set()
    for citation in citations:
        speaker = citation["participant_id"]
        result = citation_checker.check_citation(index, speaker, citation["quote"])
        checks.append({"citation": citation, "result": result})
        if result["status"] == "exact_match":
            cited.add(speaker)

    universal = re.match(
        r"^(?:all\s+participants|every\s+participant)\b", finding.strip(), re.IGNORECASE
    )
    missing = sorted(participants - cited)
    if not universal:
        scope = "rule_not_triggered"
    elif missing:
        scope = "review_missing_citations"
    else:
        scope = "all_cited_review_meaning"
    return {
        "finding": finding,
        "citation_checks": checks,
        "participants": sorted(participants),
        "verified_speakers": sorted(cited),
        "without_verified_citation": missing,
        "scope": scope,
        "semantic_verdict": "not_evaluated",
    }


def main():
    data = load_pilot()
    index = citation_checker.build_index(data)
    citations = [{"participant_id": "P01", "quote": "I want personalized event recommendations."}]
    findings = [
        "P01 explicitly requested personalized event recommendations.",
        "All participants explicitly requested personalized event recommendations.",
        "Every participant explicitly requested personalized event recommendations.",
    ]
    results = [check_scope(index, finding, citations) for finding in findings]
    lines = []
    for case in results:
        lines.append(case["finding"])
        status = case["citation_checks"][0]["result"]["status"]
        lines.append(f"  citation={status} | scope={case['scope']}")
        if case["scope"] == "review_missing_citations":
            lines.append("  Without verified citations: " + ", ".join(case["without_verified_citation"]))
    lines.append("Uncited does not mean opposed. Semantic verdicts were not evaluated.")
    record_run(
        "scope", COMMAND, "Synthetic pilot scope probe", [Path(__file__)],
        {"dataset_id": data["dataset_id"], "cases": results}, lines,
    )


if __name__ == "__main__":
    main()
