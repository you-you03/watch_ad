from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Any, Dict, Iterable, List, Tuple


@dataclass
class Keyword:
    id: str
    label: str


def _normalize_text(text: str) -> str:
    lowered = text.lower().strip()
    cleaned = re.sub(r"[\s\-_/\\|]+", "", lowered)
    return cleaned


def similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    a_norm = _normalize_text(a)
    b_norm = _normalize_text(b)
    if not a_norm or not b_norm:
        return 0.0
    return SequenceMatcher(None, a_norm, b_norm).ratio()


def _group_words_by_line(words: Iterable[Dict[str, Any]], tolerance: int) -> List[Dict[str, Any]]:
    lines: List[Dict[str, Any]] = []
    for w in sorted(words, key=lambda x: (x["top"], x["left"])):
        center = w["top"] + (w["height"] / 2.0)
        matched = None
        for line in lines:
            if abs(center - line["center"]) <= tolerance:
                matched = line
                break
        if matched is None:
            lines.append(
                {
                    "center": center,
                    "words": [w],
                }
            )
        else:
            matched["words"].append(w)
            # update center to average for stability
            matched["center"] = sum(
                ww["top"] + (ww["height"] / 2.0) for ww in matched["words"]
            ) / len(matched["words"])

    line_items: List[Dict[str, Any]] = []
    for line in lines:
        ordered = sorted(line["words"], key=lambda x: x["left"])
        line_text = " ".join(w["text"] for w in ordered).strip()
        if not line_text:
            continue
        line_conf = sum(float(w["conf"]) for w in ordered) / len(ordered)
        line_top = min(w["top"] for w in ordered)
        line_items.append(
            {
                "text": line_text,
                "confidence": line_conf,
                "top": line_top,
            }
        )
    return sorted(line_items, key=lambda x: x["top"])


def detect_query(
    ocr: Dict[str, Any],
    keywords: List[Keyword],
    max_top_ratio: float,
    line_tolerance: int,
    min_query_length: int,
) -> Dict[str, Any]:
    words = ocr.get("words", []) or []
    height = float(ocr.get("image_height", 0) or 0)
    if not words:
        return {
            "observed_query": None,
            "query_confidence": 0.0,
            "best_similarity": 0.0,
            "matched_keyword": None,
        }

    lines = _group_words_by_line(words, line_tolerance)
    if height > 0:
        lines = [line for line in lines if line["top"] <= height * max_top_ratio]
    if not lines:
        return {
            "observed_query": None,
            "query_confidence": 0.0,
            "best_similarity": 0.0,
            "matched_keyword": None,
        }

    scored: List[Tuple[float, Dict[str, Any]]] = []
    for line in lines:
        best = 0.0
        best_keyword: Keyword | None = None
        for kw in keywords:
            score = similarity(line["text"], kw.label)
            if score > best:
                best = score
                best_keyword = kw
        combined = (best * 0.6) + (line["confidence"] * 0.4)
        scored.append((combined, {"line": line, "best": best, "keyword": best_keyword}))

    scored.sort(key=lambda x: x[0], reverse=True)
    _, picked = scored[0]
    observed_query = picked["line"]["text"]
    if len(observed_query) < min_query_length:
        return {
            "observed_query": None,
            "query_confidence": 0.0,
            "best_similarity": 0.0,
            "matched_keyword": None,
        }

    query_confidence = min(1.0, (picked["best"] * 0.6) + (picked["line"]["confidence"] * 0.4))
    return {
        "observed_query": observed_query,
        "query_confidence": query_confidence,
        "best_similarity": picked["best"],
        "matched_keyword": picked["keyword"],
    }


def map_query_to_keyword(query: str | None, keywords: List[Keyword]) -> Dict[str, Any]:
    if not query:
        return {
            "keyword_id": None,
            "keyword_label": None,
            "mapping_confidence": 0.0,
            "mapping_ambiguous": False,
        }

    scored: List[Tuple[float, Keyword]] = []
    for kw in keywords:
        scored.append((similarity(query, kw.label), kw))
    scored.sort(key=lambda x: x[0], reverse=True)

    best_score, best_kw = scored[0]
    second_score = scored[1][0] if len(scored) > 1 else 0.0
    ambiguous = (best_score - second_score) < 0.05 and best_score > 0.0

    return {
        "keyword_id": best_kw.id,
        "keyword_label": best_kw.label,
        "mapping_confidence": best_score,
        "mapping_ambiguous": ambiguous,
    }
