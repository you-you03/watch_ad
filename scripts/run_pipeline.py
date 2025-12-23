from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def latest_capture_date(captures_dir: Path) -> str:
    dates = [p.name for p in captures_dir.iterdir() if p.is_dir()]
    if not dates:
        raise SystemExit("No capture folders found under captures/")
    return sorted(dates)[-1]


def run_cmd(args: list[str]) -> None:
    subprocess.run(args, check=True)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD")
    parser.add_argument("--skip-claude", action="store_true")
    parser.add_argument("--publish-notion", action="store_true")
    args = parser.parse_args()

    base = Path(__file__).resolve().parent.parent
    captures_dir = base / "captures"
    date = args.date or latest_capture_date(captures_dir)

    ocr_dir = base / "data" / "ocr" / date
    ocr_dir.mkdir(parents=True, exist_ok=True)

    run_cmd(
        [
            sys.executable,
            str(base / "scripts" / "ocr_tesseract.py"),
            "--input-dir",
            str(captures_dir / date),
            "--output-dir",
            str(ocr_dir),
            "--lang",
            "jpn+eng",
        ]
    )

    run_cmd(
        [
            sys.executable,
            str(base / "scripts" / "build_job.py"),
            "--ocr-dir",
            str(ocr_dir),
            "--keywords",
            str(base / "config" / "keywords.yml"),
            "--rules",
            str(base / "config" / "rules.yml"),
            "--output",
            str(ocr_dir / "job.json"),
        ]
    )

    if not args.skip_claude:
        run_cmd(
            [
                sys.executable,
                str(base / "scripts" / "claude_structuring.py"),
                "--date",
                date,
            ]
        )

    if args.publish_notion:
        if not os.environ.get("NOTION_TOKEN"):
            raise SystemExit("NOTION_TOKEN is required for --publish-notion")
        if not os.environ.get("NOTION_DATABASE_ID"):
            raise SystemExit("NOTION_DATABASE_ID is required for --publish-notion")
        run_cmd(
            [
                sys.executable,
                str(base / "scripts" / "notion_publish.py"),
                "--date",
                date,
            ]
        )


if __name__ == "__main__":
    main()
