from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Dict


def run_claude(prompt: str) -> Dict[str, Any]:
    proc = subprocess.run(
        [
            "claude",
            "-p",
            prompt,
            "--output-format",
            "json",
            "--allowedTools",
            "Read,Bash",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(proc.stdout)


def parse_result(payload: Dict[str, Any]) -> Dict[str, Any]:
    if "result" not in payload:
        return payload
    result = payload["result"]
    if isinstance(result, dict):
        return result
    if isinstance(result, str):
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return {"snapshot": {}, "report_markdown": result}
    return {"snapshot": {}, "report_markdown": ""}


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    args = parser.parse_args()

    base = Path(__file__).resolve().parent.parent
    job_path = base / "data" / "ocr" / args.date / "job.json"
    rules_path = base / "config" / "rules.yml"

    prompt = f"""
Create a weekly Google Ads Watch report using the project skill: google-ads-watch.

Inputs:
- OCR job: {job_path.as_posix()}
- Rules: {rules_path.as_posix()}
- Previous snapshot: data/snapshots/latest.json (if exists)
- Report template: .claude/skills/google-ads-watch/REPORT_TEMPLATE.md

Required output JSON:
{{
  "snapshot": {{...}},
  "report_markdown": "..."
}}

Rules:
- Identify the search query from job.json (observed_query). Filenames are NOT
  a source of truth.
- Use keyword mapping fields and confidence to set review_required.
- Low confidence or ambiguous mapping must go to the review queue.
"""

    out = run_claude(prompt)
    result = parse_result(out)

    snapshots_dir = base / "data" / "snapshots"
    reports_dir = base / "data" / "reports"
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    snapshot_path = snapshots_dir / f"{args.date}.json"
    snapshot_path.write_text(
        json.dumps(result.get("snapshot", {}), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (snapshots_dir / "latest.json").write_text(
        json.dumps(result.get("snapshot", {}), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (reports_dir / f"{args.date}.md").write_text(
        result.get("report_markdown", ""), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
