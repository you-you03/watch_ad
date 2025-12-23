from __future__ import annotations

import json
import mimetypes
import os
from pathlib import Path
from typing import Any, Dict, List

import requests

NOTION_API = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"


def notion_headers(token: str) -> Dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json",
    }


def notion_request(token: str, method: str, path: str, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
    url = f"{NOTION_API}{path}"
    resp = requests.request(method, url, headers=notion_headers(token), json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()


def notion_create_page(token: str, database_id: str, properties: Dict[str, Any], children: List[Dict[str, Any]]) -> str:
    payload = {
        "parent": {"database_id": database_id},
        "properties": properties,
        "children": children,
    }
    data = notion_request(token, "POST", "/pages", payload)
    return data["id"]


def notion_create_file_upload(token: str, filename: str, content_type: str) -> Dict[str, Any]:
    payload = {"filename": filename, "content_type": content_type}
    return notion_request(token, "POST", "/file_uploads", payload)


def notion_send_file_upload(upload_url: str, file_path: Path) -> None:
    with file_path.open("rb") as f:
        resp = requests.put(upload_url, data=f, timeout=60)
    resp.raise_for_status()


def notion_append_blocks(token: str, page_id: str, blocks: List[Dict[str, Any]]) -> None:
    payload = {"children": blocks}
    notion_request(token, "PATCH", f"/blocks/{page_id}/children", payload)


def build_blocks_from_report(report_text: str) -> List[Dict[str, Any]]:
    blocks: List[Dict[str, Any]] = []
    for line in report_text.splitlines():
        stripped = line.rstrip()
        if not stripped:
            continue
        if stripped.startswith("### "):
            blocks.append(
                {
                    "object": "block",
                    "type": "heading_3",
                    "heading_3": {"rich_text": [{"type": "text", "text": {"content": stripped[4:]}}]},
                }
            )
        elif stripped.startswith("## "):
            blocks.append(
                {
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {"rich_text": [{"type": "text", "text": {"content": stripped[3:]}}]},
                }
            )
        elif stripped.startswith("# "):
            blocks.append(
                {
                    "object": "block",
                    "type": "heading_1",
                    "heading_1": {"rich_text": [{"type": "text", "text": {"content": stripped[2:]}}]},
                }
            )
        elif stripped.startswith("- "):
            blocks.append(
                {
                    "object": "block",
                    "type": "bulleted_list_item",
                    "bulleted_list_item": {
                        "rich_text": [{"type": "text", "text": {"content": stripped[2:]}}]
                    },
                }
            )
        else:
            blocks.append(
                {
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {"rich_text": [{"type": "text", "text": {"content": stripped}}]},
                }
            )
    return blocks


def image_block_from_upload(file_upload_id: str) -> Dict[str, Any]:
    return {
        "object": "block",
        "type": "image",
        "image": {
            "type": "file_upload",
            "file_upload": {"id": file_upload_id},
        },
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    args = parser.parse_args()

    token = os.environ.get("NOTION_TOKEN")
    database_id = os.environ.get("NOTION_DATABASE_ID")
    if not token or not database_id:
        raise SystemExit("NOTION_TOKEN and NOTION_DATABASE_ID are required")

    base = Path(__file__).resolve().parent.parent
    report_path = base / "data" / "reports" / f"{args.date}.md"
    report_text = report_path.read_text(encoding="utf-8") if report_path.exists() else ""

    properties = {
        "Name": {"title": [{"type": "text", "text": {"content": f"Weekly Ads Watch - {args.date}"}}]},
        "Date": {"date": {"start": args.date}},
        "Status": {"select": {"name": "Draft"}},
    }
    page_id = notion_create_page(token, database_id, properties, build_blocks_from_report(report_text))

    captures_dir = base / "captures" / args.date
    if not captures_dir.exists():
        return

    image_blocks: List[Dict[str, Any]] = []
    for image_path in sorted(captures_dir.glob("*.png")):
        content_type, _ = mimetypes.guess_type(image_path.name)
        content_type = content_type or "image/png"
        upload = notion_create_file_upload(token, image_path.name, content_type)
        notion_send_file_upload(upload["upload_url"], image_path)
        image_blocks.append(image_block_from_upload(upload["id"]))

    if image_blocks:
        notion_append_blocks(token, page_id, image_blocks)


if __name__ == "__main__":
    main()
