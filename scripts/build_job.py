from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import yaml

from query_mapper import Keyword, detect_query, map_query_to_keyword


def load_keywords(path: Path) -> List[Keyword]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    items = data.get("keywords", []) or []
    return [Keyword(id=item["id"], label=item["label"]) for item in items]


def load_rules(path: Path) -> Dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return data


def capture_rel_path(image_path: str | None) -> str | None:
    if not image_path:
        return None
    parts = Path(image_path).parts
    if "captures" in parts:
        idx = parts.index("captures")
        return "/".join(parts[idx:])
    return image_path


def build_item(ocr: Dict[str, Any], keywords: List[Keyword], rules: Dict[str, Any]) -> Dict[str, Any]:
    query_rules = rules.get("query_detection", {})
    detection = detect_query(
        ocr,
        keywords,
        max_top_ratio=float(query_rules.get("max_top_ratio", 0.25)),
        line_tolerance=int(query_rules.get("line_y_tolerance", 12)),
        min_query_length=int(query_rules.get("min_query_length", 4)),
    )

    mapping = map_query_to_keyword(detection.get("observed_query"), keywords)

    return {
        "image": ocr.get("image"),
        "evidence_image": capture_rel_path(ocr.get("image")),
        "ocr": ocr,
        "observed_query": detection.get("observed_query"),
        "query_confidence": detection.get("query_confidence"),
        "keyword_id": mapping.get("keyword_id"),
        "keyword_label": mapping.get("keyword_label"),
        "mapping_confidence": mapping.get("mapping_confidence"),
        "mapping_ambiguous": mapping.get("mapping_ambiguous"),
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--ocr-dir", required=True)
    parser.add_argument("--keywords", required=True)
    parser.add_argument("--rules", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    ocr_dir = Path(args.ocr_dir)
    keywords = load_keywords(Path(args.keywords))
    rules = load_rules(Path(args.rules))

    items: List[Dict[str, Any]] = []
    for item_path in sorted(ocr_dir.glob("*.json")):
        if item_path.name == "job.json":
            continue
        ocr = json.loads(item_path.read_text(encoding="utf-8"))
        items.append(build_item(ocr, keywords, rules))

    output = {
        "date": ocr_dir.name,
        "items": items,
    }
    Path(args.output).write_text(
        json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
