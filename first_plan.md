以下は「OCRは全自動で走らせるが、怪しい箇所だけ人が確認する」前提で、Claude Skills（Agent Skills）を中核に据えた運用が成立するように、必要ドキュメント／ファイル構成／セットアップ手順まで一式を提示します。

---

## 1) 最終的に手に入る状態（成果物の定義）

* 週1回、8キーワード分の **Google検索結果（スポンサー枠）スクリーンショット** が取り込まれる
* OCRにより、スポンサー広告の「見出し／説明／表示URL等」を抽出し、**信頼度（confidence）を付与**
* **低信頼（怪しい）部分のみ**「要確認リスト」としてレポート内に隔離され、人が該当スクショで確認できる
* Notionに、週次の **監視レポート（差分＋要確認）** が自動作成される
* レポートには、各キーワードの広告キャプチャ（画像）も添付される（NotionのDirect Uploadで私有ファイルとして格納） ([developers.notion.com][1])

---

## 2) 実現方式（前提と割り切り）

* **Google検索の自動操作（ブラウザ操作／シークレット起動／クリック自動化）を中核にしない**
  → ここを自動化すると不確実性が跳ね上がり、運用が崩れます。
* 代わりに、**人がブックマークフォルダを開いてスクショ撮影 → リポジトリにアップロード**までを手動に固定。
* 以降（OCR→構造化→Notionレポート→差分→要確認抽出）はGitHub Actionsで週次自動。

---

## 3) リポジトリ構成（この形で作れば動線が通ります）

```text
.
├─ .claude/
│  └─ skills/
│     └─ google-ads-watch/
│        ├─ SKILL.md
│        ├─ REFERENCE.md
│        ├─ REPORT_TEMPLATE.md
│        └─ RUNBOOK.md
├─ .github/
│  └─ workflows/
│     └─ ads_watch.yml
├─ captures/
│  └─ 2025-12-23/                # 週次で増える（例）
│     ├─ kw01.png
│     ├─ kw02.png
│     └─ ...
├─ config/
│  ├─ keywords.yml
│  └─ rules.yml
├─ data/
│  ├─ ocr/                       # OCR中間成果物
│  ├─ snapshots/                 # 構造化データ（週次）
│  └─ reports/                   # 生成レポート（Markdown）
├─ scripts/
│  ├─ run_pipeline.py
│  ├─ ocr_tesseract.py
│  ├─ claude_structuring.py
│  └─ notion_publish.py
├─ requirements.txt
├─ CAPTURE_GUIDE.md
└─ NOTION_SCHEMA.md
```

Claude Skills は **Project Skills** として `.claude/skills/` 配下に置くと自動検出されます。 ([Claude Code][2])
また Skills は `SKILL.md`（指示）＋任意の補助ファイル（テンプレやスクリプト）で構成します。 ([Claude Code][2])

---

## 4) 必須ドキュメント（Markdownファイル原稿）

### 4.1 `.claude/skills/google-ads-watch/SKILL.md`

```md
---
name: google-ads-watch
description: >
  Google検索のスポンサー広告（検索結果上部/下部）を監視するためのスキル。
  8キーワード分の検索結果スクリーンショットを入力として、
  OCR結果を構造化し、前回スナップショットとの差分と「要確認（低信頼）箇所」を抽出して
  Notionに週次レポートを作成する。
  トリガー語: スポンサー広告監視, Google広告監視, 検索広告, OCR, 週次レポート, Notion
allowed-tools: Read, Bash
---

# Google Ads Watch Skill

## Purpose
週次で「検索結果のスポンサー枠」を記録し、変化（差分）と要確認点を短時間でレビュー可能にする。

## Inputs（ファイル）
- `captures/<DATE>/` : 8枚のスクリーンショット（kw01.png〜kw08.png）
- `config/keywords.yml` : 監視キーワード定義
- `config/rules.yml` : 信頼度しきい値、抽出ルール
- `data/snapshots/latest.json` : 前回の構造化スナップショット（存在すれば差分算出）

## Outputs（生成物）
- `data/snapshots/<DATE>.json` : 今週の構造化スナップショット
- `data/reports/<DATE>.md` : 週次レポート（差分＋要確認）
- Notionに「週次監視レポート」ページを作成（画像添付＋要確認リスト）

## Procedure（高レベル手順）
1. OCR中間成果物（`data/ocr/<DATE>/`）を参照し、広告ブロックを抽出して構造化する。
2. 前回スナップショットとの差分（新規/消滅/文言変更）を作る。
3. OCR信頼度が低い箇所を「要確認」へ集約し、エビデンス（該当画像）を必ず添付する。
4. `REPORT_TEMPLATE.md` に従いレポートを生成する。

## Quality Gate（要確認の扱い）
- `rules.yml` の閾値未満のテキストは「確定情報」として扱わず、必ず要確認へ送る。
- 要確認が0件でも「0件」と明記する。

## References
- 詳細仕様: `REFERENCE.md`
- レポート形式: `REPORT_TEMPLATE.md`
- 運用手順: `RUNBOOK.md`
```

> `allowed-tools` はClaude CodeのSkillsで利用でき、許可ツールを制限できます。 ([Claude Code][2])
> 補助ファイル参照は **SKILL.mdから1段** に抑える（深いネスト参照を避ける）が推奨です。 ([Claude デベロッパー プラットフォーム][3])

---

### 4.2 `.claude/skills/google-ads-watch/REFERENCE.md`

```md
# REFERENCE — Google Ads Watch

## 1. スコープ
- 対象: Google検索結果ページに表示されるスポンサー広告（検索広告）
- 対象外: ディスプレイ広告、YouTube広告、ショッピング広告（別スキル化推奨）

## 2. 入力要件（スクショ）
- シークレットモード
- 位置情報・言語・端末は固定（同条件比較のため）
- 1キーワード=1スクショ（上部スポンサー枠が見える位置）
- ファイル命名: kw01.png〜kw08.png

## 3. データモデル（スナップショットJSON）
### ad_unit
- keyword_id: "kw01"
- observed_at: ISO8601
- position: "top" | "bottom" | "unknown"
- advertiser: string | null
- headline: string | null
- description: string | null
- display_url: string | null
- landing_url_hint: string | null
- ocr_confidence: 0.0-1.0
- review_required: boolean
- evidence_image: path（captures内の相対パス）

## 4. 信頼度（review_required）の判定
- rules.yml の `confidence_threshold` 未満 → review_required=true
- 文字化け・記号過多・短すぎる（rules.yml） → review_required=true
- 重要フィールド欠落（headline等） → review_required=true

## 5. 差分（前回比）
- new_ads: 今週出現
- removed_ads: 消滅
- changed_ads: 文言/表示URL変更
- unchanged_ads: 変更なし
※差分は keyword_id 単位で比較し、headline+display_url を主要キーとして扱う。

## 6. レポートの必須セクション
- Executive Summary（3行）
- Changes（差分一覧）
- Review Queue（要確認）
- Evidence（スクショ一覧）
```

---

### 4.3 `.claude/skills/google-ads-watch/REPORT_TEMPLATE.md`

```md
# Weekly Google Ads Watch Report — {{DATE}}

## Executive Summary
- {{SUMMARY_LINE_1}}
- {{SUMMARY_LINE_2}}
- {{SUMMARY_LINE_3}}

## Coverage
- Keywords: 8
- Captures received: {{CAPTURE_COUNT}} / 8
- Review required items: {{REVIEW_COUNT}}

## Changes (vs previous)
### New
{{NEW_LIST}}

### Removed
{{REMOVED_LIST}}

### Changed
{{CHANGED_LIST}}

## Review Queue（要確認）
ルール: confidence閾値未満、欠落、文字化け等は確定扱い禁止。該当スクショで人が確認する。

{{REVIEW_TABLE}}

## Evidence（スクショ）
{{EVIDENCE_LINKS}}
```

---

### 4.4 `CAPTURE_GUIDE.md`

```md
# CAPTURE_GUIDE — 週次スクショ取得

## 目的
同一条件で「スポンサー枠」を比較可能にする。

## 手順（毎週）
1. Chromeでシークレットウィンドウを開く
2. ブックマークフォルダ（8キーワード）を「すべて開く」
3. 各タブでスポンサー枠が見える位置にスクロール（上部）
4. 1タブ=1枚スクショ（kw01〜kw08に対応）
5. `captures/YYYY-MM-DD/` を作成し、kw01.png〜kw08.pngで保存
6. GitHubにpush（mainブランチ）

## 注意
- 言語/地域/ログイン状態が変わると差分の意味が壊れる。固定する。
- 取得漏れがあってもpushは行う（欠損としてレポート化する）。
```

---

### 4.5 `NOTION_SCHEMA.md`

```md
# NOTION_SCHEMA — データベース設計

## Database: Ads Watch Reports
推奨プロパティ
- Name (title): "Weekly Ads Watch — YYYY-MM-DD"
- Date (date)
- Status (select): Draft / Published / Missing Captures
- Capture Count (number)
- Review Count (number)
- Keywords (multi_select): kw01〜kw08
- Run ID (text): GitHub Actions run id
- Snapshot File (files): 生成スナップショットJSON（任意）

## Page Content（children blocks）
- レポートMarkdownをそのまま貼る（セクション見出し＋表）
- Evidenceとしてスクショ画像ブロックを8枚添付
- Review Queueはテーブル表現（Notion表 or Markdown表をブロック化）
```

Notionは **20MBまでのファイルをDirect Uploadでアップロードし、ページやブロックに添付**できます（file_uploads→send→block/pageへattach）。 ([developers.notion.com][1])
ページ作成は `Create a page` で `children` にブロックを渡せます。 ([developers.notion.com][4])

---

## 5) 必要なコード（Python/YAMLの最小セット）

### 5.1 `requirements.txt`

```txt
requests==2.32.3
pytesseract==0.3.13
Pillow==10.4.0
PyYAML==6.0.2
```

### 5.2 `config/keywords.yml`（例）

```yml
keywords:
  - id: kw01
    label: "キーワード1"
    note: "検索条件メモ"
  - id: kw02
    label: "キーワード2"
  - id: kw03
    label: "キーワード3"
  - id: kw04
    label: "キーワード4"
  - id: kw05
    label: "キーワード5"
  - id: kw06
    label: "キーワード6"
  - id: kw07
    label: "キーワード7"
  - id: kw08
    label: "キーワード8"
```

### 5.3 `config/rules.yml`（要確認ルール）

```yml
ocr:
  lang: "jpn+eng"
review_gate:
  confidence_threshold: 0.80
  min_headline_length: 6
  suspicious_char_ratio: 0.20
```

### 5.4 `scripts/ocr_tesseract.py`（OCR中間成果物生成：骨格）

```python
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
        t = (data["text"][i] or "").strip()
        if not t:
            continue
        # tesseract conf: -1〜100（環境差あり）を0〜1へ正規化
        raw_conf = float(data["conf"][i])
        conf = max(0.0, min(1.0, raw_conf / 100.0))
        words.append(
            OCRWord(
                text=t,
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
        (out_dir / f"{png.stem}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
```

### 5.5 `scripts/claude_structuring.py`（Skillsで構造化・レポート生成：骨格）

Claude Codeのヘッドレス実行は `claude -p` と `--output-format` 等で可能です。 ([Claude Code][5])
（Skillsは `.claude/skills/` に置いたものが自動検出されます。 ([Claude Code][2])）

```python
from __future__ import annotations
import json
import subprocess
from pathlib import Path


def run_claude(prompt: str) -> dict:
    # claude CLIが利用可能である前提（GitHub Actionsでnpm install等）
    proc = subprocess.run(
        ["claude", "-p", prompt, "--output-format", "json", "--allowedTools", "Read,Bash"],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(proc.stdout)


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    args = parser.parse_args()

    job_path = Path(f"data/ocr/{args.date}/job.json")
    prompt = f"""
スポンサー広告監視（Google広告監視）の週次レポートを作成する。
Project Skill: google-ads-watch を前提に処理する。

やること:
1) {job_path.as_posix()} をReadで読み、8キーワード分のOCR結果を構造化（ad_unit配列）
2) data/snapshots/latest.json が存在する場合は差分を算出
3) REPORT_TEMPLATE.mdの形式でMarkdownを生成
4) 返却はJSONで:
{{
  "snapshot": {{...}},
  "report_markdown": "..."
}}
"""

    out = run_claude(prompt)
    # out["result"] の中にモデル出力が入る前提（CLI仕様に合わせて調整）
    result = json.loads(out["result"])

    Path("data/snapshots").mkdir(parents=True, exist_ok=True)
    Path("data/reports").mkdir(parents=True, exist_ok=True)

    Path(f"data/snapshots/{args.date}.json").write_text(json.dumps(result["snapshot"], ensure_ascii=False, indent=2), encoding="utf-8")
    Path(f"data/reports/{args.date}.md").write_text(result["report_markdown"], encoding="utf-8")


if __name__ == "__main__":
    main()
```

### 5.6 `scripts/notion_publish.py`（Notionへページ作成＋画像アップロード：方針）

NotionのDirect Uploadは **(1) file_uploads作成 → (2) sendでmultipartアップロード → (3) image/fileブロックへattach** の3段です。 ([developers.notion.com][1])
ページ作成は `Create a page` を使用します。 ([developers.notion.com][4])

> コード全文は長くなるため、ここでは「必要になる関数単位」を明示します。実装時はこの骨格で十分です。

```python
# 必要関数一覧（実装する順）
# - notion_create_page(database_id, properties, children) -> page_id
# - notion_create_file_upload(filename, content_type) -> {id, upload_url}
# - notion_send_file_upload(file_upload_id, upload_url, file_path) -> status
# - notion_append_blocks(page_id, blocks) -> None
# 画像は「imageブロック」で file_upload を指定して添付する。
```

---

### 5.7 `.github/workflows/ads_watch.yml`（週次実行）

GitHub Actionsの `schedule` は **UTC基準**、最短5分間隔、遅延・ドロップ条件も明記されています。 ([GitHub Docs][6])

```yml
name: weekly-ads-watch

on:
  workflow_dispatch:
  schedule:
    # JST月曜09:00 = UTC月曜00:00
    - cron: "0 0 * * 1"

jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install OCR + deps
        run: |
          sudo apt-get update
          sudo apt-get install -y tesseract-ocr tesseract-ocr-jpn
          pip install -r requirements.txt

      - name: Install Claude Code CLI
        run: |
          npm install -g @anthropic-ai/claude-code

      - name: Build OCR artifacts
        run: |
          python scripts/ocr_tesseract.py --input-dir "captures/$(ls -1 captures | sort | tail -n 1)" --output-dir "data/ocr/$(ls -1 captures | sort | tail -n 1)"

      - name: Create job.json
        run: |
          DATE=$(ls -1 captures | sort | tail -n 1)
          python - << 'PY'
          import json, os
          from pathlib import Path
          date = os.environ.get("DATE") or ""
          ocr_dir = Path(f"data/ocr/{date}")
          job = {"date": date, "items": []}
          for p in sorted(ocr_dir.glob("kw*.json")):
            job["items"].append(json.loads(p.read_text(encoding="utf-8")))
          (ocr_dir / "job.json").write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")
          PY

      - name: Generate report with Claude Skill
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          DATE=$(ls -1 captures | sort | tail -n 1)
          python scripts/claude_structuring.py --date "$DATE"

      - name: Publish to Notion
        env:
          NOTION_TOKEN: ${{ secrets.NOTION_TOKEN }}
          NOTION_DATABASE_ID: ${{ secrets.NOTION_DATABASE_ID }}
        run: |
          DATE=$(ls -1 captures | sort | tail -n 1)
          python scripts/notion_publish.py --date "$DATE"
```

---

## 6) セットアップ手順（この順番で完了します）

### 6.1 Notion側

1. Notionでデータベース「Ads Watch Reports」を作成（`NOTION_SCHEMA.md`通り）
2. NotionでIntegrationを作成し、トークン（`NOTION_TOKEN`）を取得
3. データベースをIntegrationに共有（Share → Integrationを招待）
4. データベースID（`NOTION_DATABASE_ID`）を控える

### 6.2 GitHub側

1. リポジトリに上記構成でファイルを配置
2. GitHub Secretsに以下を登録

   * `ANTHROPIC_API_KEY`（Claude Code CLIで使用） ([Claude Code][5])
   * `NOTION_TOKEN`
   * `NOTION_DATABASE_ID`
3. `.github/workflows/ads_watch.yml` をmainブランチに置く
   ※scheduleは **デフォルトブランチに存在**しないと動きません。 ([GitHub Docs][7])

### 6.3 初回テスト

1. `captures/YYYY-MM-DD/kw01.png〜kw08.png` を入れてpush
2. GitHub Actionsで `workflow_dispatch` を手動実行
3. Notionにページが作成され、画像とレポートが付くことを確認

---

## 7) 「怪しいところだけ人が見る」運用の作り込み（最重要）

* `avg_confidence < 0.80` のキーワードは **丸ごと要確認**に送る（早い・確実）
* さらに精密にやるなら、`words` の conf を使って

  * 見出し候補（上部領域）に低confが集中
  * 文字化け比率が閾値超過
  * headlineが短すぎる／欠落
    を「review_required=true」にする（REFERENCEに記載済み）
* Notionページの **Review Queue** に「キーワードID／抽出文言／conf／スクショ」まで載せれば、人は該当タブだけ見れば終わります。

---

## 8) 質問への結論（skillsでOCRできるか）

* Skills自体は「OCRエンジン」ではなく、**指示＋補助スクリプトを束ねるパッケージ**です。 ([Claude Code][2])
* 従って「OCRを走らせる」ことは **Skillからスクリプト（tesseract等）を呼ぶ設計**で実現します。
* Notionへの画像添付は、Notion APIのDirect Uploadで私有アップロードが可能です。 ([developers.notion.com][1])

---

必要な準備物は上記で過不足ありません。次のステップとしては、まずこの構成でリポジトリにファイルを置き、`workflow_dispatch` で1回通してから、`confidence_threshold` とレポート粒度（差分のキー）を現物に合わせて詰めるのが最短です。

[1]: https://developers.notion.com/docs/uploading-small-files "Uploading small files"
[2]: https://code.claude.com/docs/en/skills "Agent Skills - Claude Code Docs"
[3]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices "Skill authoring best practices - Claude Docs"
[4]: https://developers.notion.com/reference/post-page "Create a page"
[5]: https://code.claude.com/docs/en/headless "Run Claude Code programmatically - Claude Code Docs"
[6]: https://docs.github.com/actions/using-workflows/workflow-syntax-for-github-actions "Workflow syntax for GitHub Actions - GitHub Docs"
[7]: https://docs.github.com/actions/learn-github-actions/events-that-trigger-workflows "Events that trigger workflows - GitHub Docs"
