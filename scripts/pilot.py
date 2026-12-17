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


def record_run(name, command, title, files, audit, lines):
    now = datetime.now(timezone.utc)
    report = ROOT / "reports" / f"{name}-{now:%Y%m%dT%H%M%S%fZ}.json"
    paths = [DATA, Path(citation_checker.__file__), Path(__file__), *files]
    audit = {
        **audit,
        "time_utc": now.isoformat(),
        "command": command,
        "sha256": {
            str(path.resolve().relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in paths
        },
    }
    report.parent.mkdir(exist_ok=True)
    with report.open("x", encoding="utf-8") as output:
        json.dump(audit, output, indent=2, ensure_ascii=False)
        output.write("\n")
    text = "\n".join([*lines, f"Audit: {report.relative_to(ROOT)}"])
    with (ROOT / "RUN_LOG.md").open("a", encoding="utf-8") as log:
        log.write(f"\n## {now.isoformat()} — {title}\n\n")
        log.write(f"Command: `{command}`\n\n```text\n{text}\n```\n")
    print(text)
