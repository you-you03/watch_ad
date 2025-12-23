from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import pytesseract
from PIL import Image


@dataclass
class OCRWord:
    text: str
    conf: float
    left: int
    top: int
    width: int
    height: int


def ocr_image(image_path: Path, lang: str) -> Dict[str, Any]:
    img = Image.open(image_path)
    data = pytesseract.image_to_data(img, lang=lang, output_type=pytesseract.Output.DICT)

    words: List[OCRWord] = []
    n = len(data.get("text", []))
    for i in range(n):
        text = (data["text"][i] or "").strip()
        if not text:
            continue
        # tesseract conf: -1..100 -> 0..1
        raw_conf = float(data["conf"][i])
        conf = max(0.0, min(1.0, raw_conf / 100.0))
        words.append(
            OCRWord(
                text=text,
                conf=conf,
                left=int(data["left"][i]),
                top=int(data["top"][i]),
                width=int(data["width"][i]),
                height=int(data["height"][i]),
            )
        )

    avg_conf = sum(w.conf for w in words) / len(words) if words else 0.0
    plain_text = " ".join(w.text for w in words)

    return {
        "image": str(image_path),
        "image_width": img.width,
        "image_height": img.height,
        "avg_confidence": avg_conf,
        "text": plain_text,
        "words": [w.__dict__ for w in words],
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--lang", default="jpn+eng")
    args = parser.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for png in sorted(in_dir.glob("*.png")):
        result = ocr_image(png, args.lang)
        (out_dir / f"{png.stem}.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
