"""Aggregate supplied evidence relations after checking every expected turn."""

import hashlib
import json
import webbrowser
from pathlib import Path

from citation_checker import build_index, check_generated_evidence
from scripts.pilot import DATA, record_run

EXAMPLES = DATA.with_name("reminder_examples.json")
EXAMPLE_SHA = "faf205944d0cc68a6f517dc495cfef7d66f345a4aa313daf9bba38c514a59e6a"
PAGE = Path(__file__).with_suffix(".html")
RELATIONS = ("support", "counter", "context")


class ScanError(ValueError):
    """A safe diagnostic with positions or known development IDs only."""


def scan(turns, expected_ids, classify):
    """Use an independent roster. A partial pass must never yield a finding."""
    expected = list(expected_ids)
    if not expected or len(set(expected)) != len(expected):
        raise ScanError("Empty or duplicate source roster")
    if not isinstance(turns, list):
        raise ScanError("Unreadable list of answers")
    by_id = {}
    for position, turn in enumerate(turns, 1):
        if not isinstance(turn, dict) or turn.get("source_id") not in expected:
            raise ScanError(f"Unexpected source at answer {position}")
        sid = turn["source_id"]
        if sid in by_id:
            raise ScanError(f"Duplicate answer at position {position}")
        by_id[sid] = turn

    checked, errors = {}, []
    for position, sid in enumerate(expected, 1):
        source = by_id.get(sid)
        if source is None:
            errors.append(f"answer {position} missing")
            continue
        text = source.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"answer {position} unreadable")
            continue
        try:
            relation = classify(source)
        except (ValueError, KeyError, TypeError, AttributeError, OSError, RuntimeError):
            errors.append(f"answer {position} could not be processed")
            continue
        if relation not in RELATIONS:
            errors.append(f"answer {position} has no valid relation")
            continue
        checked[sid] = relation

    if errors or set(checked) != set(expected):
        raise ScanError(", ".join(errors) or "Coverage mismatch")
    pos = [sid for sid, kind in checked.items() if kind == "support"]
    neg = [sid for sid, kind in checked.items() if kind == "counter"]
    if pos and neg:
        status = "mixed"
    elif pos:
        status = "supported"
    elif neg:
        status = "contradicted"
    else:
        status = "insufficient"
    return {"status": status, "expected_ids": expected, "checked_ids": list(checked),
            "relations": checked, "supporting_ids": pos, "counter_ids": neg}


def unique_keys(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ScanError("Duplicate field or source ID")
    return obj


def review(data):
    if (data["dataset_id"] != "tonightly_reminder_demo" or data["data_type"] != "synthetic"
            or data["participant_id"] != "S01"):
        raise ScanError("Use the synthetic reminder examples only")
    pid = data["participant_id"]
    cases = data["scenarios"]
    if [c["id"] for c in cases] != ["no_support", "elsewhere", "opposed", "conflict"]:
        raise ScanError("Unexpected demo scenario list")
    findings = []
    for number, case in enumerate(cases, 1):
        annotations = case["annotations"]
        turns = case["turns"]

        def relation(row):
            entry = annotations[row["source_id"]]
            if entry["source_text"] != row["text"]:
                raise ValueError("Stale annotation")
            return entry["relation"]

        try:
            result = scan(turns, annotations.keys(), relation)
        except ScanError as error:
            raise ScanError(f"Scenario {number}: {error}") from error
        index = build_index({"participants": [{"participant_id": pid, "turns": turns}]})
        citation = check_generated_evidence(index, case["citation"])
        if not citation["valid"]:
            raise ScanError(f"Scenario {number}: invalid citation")
        rows = [{"id": t["source_id"], "pid": pid, "raw": t["text"], "cn": t["cn"],
                 "kind": result["relations"][t["source_id"]]} for t in turns]
        findings.append({**result, "id": case["id"], "title": case["title"], "turns": rows,
                         "citation": case["citation"], "citation_check": citation})
    return {"status": "complete", "participant_id": pid, "claim": data["claim"],
            "dataset_id": data["dataset_id"], "relation_origin": data["relation_origin"],
            "scenarios": findings}


def run(open_page):
    command = "python3 -m scripts.validate --full-scan" + (" --open" if open_page else "")
    title = "Full transcript coverage on synthetic examples"
    paths = [Path(__file__), Path(__file__).with_name("validate.py"), PAGE, EXAMPLES]
    step = "reminder_examples.json"
    try:
        raw = EXAMPLES.read_text(encoding="utf-8")
        result = review(json.loads(raw, object_pairs_hook=unique_keys))
        # The UI includes example-specific explanations. Changes require a new
        # reviewed version, including when a turn and its annotation both vanish.
        if hashlib.sha256(raw.encode()).hexdigest() != EXAMPLE_SHA:
            raise ScanError("Example content changed. Check the source roster and explanations")
        step = "full_scan.html"
        template = PAGE.read_text(encoding="utf-8")
        if template.count("{{AUDIT_DATA}}") != 1:
            raise ScanError("Missing or duplicate report data block")
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as error:
        detail = str(error) if isinstance(error, ScanError) else type(error).__name__
        reason = f"Stopped in {step}: {detail}. No findings issued."
        record_run("coverage", command, title, paths, {"status": "stopped", "reason": reason},
                   [reason], include_pilot=False)
        return 1

    def render(audit, _):
        payload = json.dumps(audit, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
        return template.replace("{{AUDIT_DATA}}", payload)

    lines = ["Synthetic examples | Preassigned relations | No model called"]
    for item in result["scenarios"]:
        lines.append(f"{item['id']} | {len(item['checked_ids'])}/{len(item['expected_ids'])} "
                     f"checked | {item['status']}")
    report = record_run("coverage", command, title, paths, result, lines,
                        render_html=render, include_pilot=False)
    if open_page:
        webbrowser.open(report.with_suffix(".html").as_uri())
    return 0
