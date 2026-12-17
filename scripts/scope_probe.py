"""Compare claim wording with a fixed citation on the synthetic Tonightly pilot."""

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import citation_checker


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/development/transcripts.json"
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
    data = json.loads(DATA.read_text(encoding="utf-8"))
    if data.get("data_type") != "synthetic" or data.get("dataset_id") != "tonightly_pilot_dev":
        raise ValueError("This probe requires the synthetic Tonightly development pilot")
    index = citation_checker.build_index(data)
    citations = [{"participant_id": "P01", "quote": "I want personalized event recommendations."}]
    findings = [
        "P01 explicitly requested personalized event recommendations.",
        "All participants explicitly requested personalized event recommendations.",
        "Every participant explicitly requested personalized event recommendations.",
    ]
    results = [check_scope(index, finding, citations) for finding in findings]
    now = datetime.now(timezone.utc)
    report = ROOT / "reports" / f"scope-{now:%Y%m%dT%H%M%S%fZ}.json"
    files = [DATA, Path(__file__).resolve(), Path(citation_checker.__file__).resolve()]
    audit = {
        "time_utc": now.isoformat(),
        "command": COMMAND,
        "dataset_id": data["dataset_id"],
        "sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in files
        },
        "cases": results,
    }
    report.parent.mkdir(exist_ok=True)
    with report.open("x", encoding="utf-8") as output:
        json.dump(audit, output, indent=2, ensure_ascii=False)
        output.write("\n")

    lines = []
    for case in results:
        lines.append(case["finding"])
        status = case["citation_checks"][0]["result"]["status"]
        lines.append(f"  citation={status} | scope={case['scope']}")
        if case["scope"] == "review_missing_citations":
            lines.append("  Without verified citations: " + ", ".join(case["without_verified_citation"]))
    lines.append("Uncited does not mean opposed. Semantic verdicts were not evaluated.")
    report_path = report.relative_to(ROOT)
    lines.append(f"Audit: {report_path}")
    text = "\n".join(lines)
    with (ROOT / "RUN_LOG.md").open("a", encoding="utf-8") as log:
        log.write(f"\n## {now.isoformat()} — Synthetic pilot scope probe\n\n")
        log.write(f"Command: `{COMMAND}`\n\n```text\n{text}\n```\n")
    print(text)


if __name__ == "__main__":
    main()
