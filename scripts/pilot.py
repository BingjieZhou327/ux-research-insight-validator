"""Load the development pilot and record reproducible, offline probe runs."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import citation_checker


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/development/transcripts.json"


def load_pilot():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    if data.get("data_type") != "synthetic" or data.get("dataset_id") != "tonightly_pilot_dev":
        raise ValueError("This probe requires the synthetic Tonightly development pilot")
    return data


def record_run(name, command, title, files, audit, lines, *, render_html=None,
               include_pilot=True):
    now = datetime.now(timezone.utc)
    report = ROOT / "reports" / f"{name}-{now:%Y%m%dT%H%M%S%fZ}.json"
    paths = [Path(citation_checker.__file__), Path(__file__), *files]
    if include_pilot:
        paths.insert(0, DATA)
    if audit.get("status") == "stopped":
        audit["missing_files"] = [
            str(path.resolve().relative_to(ROOT)) for path in paths if not path.is_file()
        ]
        paths = [path for path in paths if path.is_file()]
    hashes = {}
    for path in paths:
        name_key = str(path.resolve().relative_to(ROOT))
        try:
            hashes[name_key] = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError:
            if audit.get("status") != "stopped":
                raise
            audit.setdefault("unreadable_files", []).append(name_key)
    audit = {
        **audit,
        "time_utc": now.isoformat(),
        "command": command,
        "sha256": hashes,
    }
    artifacts = {report: json.dumps(audit, indent=2, ensure_ascii=False) + "\n"}
    if render_html:
        page = report.with_suffix(".html")
        artifacts[page] = render_html(audit, report.name)
        lines = [*lines, f"Review: {page.relative_to(ROOT)}"]
    text = "\n".join([*lines, f"Audit: {report.relative_to(ROOT)}"])
    report.parent.mkdir(exist_ok=True)
    created = []
    try:
        for path, contents in artifacts.items():
            with path.open("x", encoding="utf-8") as output:
                created.append(path)
                output.write(contents)
        with (ROOT / "RUN_LOG.md").open("a", encoding="utf-8") as log:
            log.write(
                f"\n## {now.isoformat()} — {title}\n\n"
                f"Command: `{command}`\n\n```text\n{text}\n```\n"
            )
    except OSError:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    print(text)
    return report
