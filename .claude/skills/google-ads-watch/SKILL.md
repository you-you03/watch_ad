---
name: google-ads-watch
description: >
  Google検索の広告を週次で監視します。キーワードセットのスクリーンショットを取得し、
  OCRを実行し、検索ボックスのテキスト（ファイル名ではない）からクエリを識別し、
  前回のスナップショットと比較し、低信頼度フィールドのレビューキューを含む
  Notion対応レポートを生成します。
allowed-tools: Read, Bash
---

# Google Ads Watch スキル

## 目的
OCR信頼度ゲートと人間によるレビューキューを使用して、Google検索の広告の週次変更を追跡します。

## 入力
- `captures/<DATE>/` : スクリーンショット（任意のファイル名、png形式）
- `config/keywords.yml` : キーワード定義
- `config/rules.yml` : 閾値とOCRオプション
- `data/snapshots/latest.json` : 前回のスナップショット（オプション）

## 出力
- `data/snapshots/<DATE>.json`
- `data/reports/<DATE>.md`
- Notionページ（オプション、`scripts/notion_publish.py`経由）

## 手順
1. `data/ocr/<DATE>/` のOCR出力を使用して構造化された広告ユニットを構築します。
2. 検索ボックスのテキストから検索クエリを検出し、キーワードにマッピングします。
3. 存在する場合、`data/snapshots/latest.json` との差分を計算します。
4. `REPORT_TEMPLATE.md` を使用してレポートを生成し、レビューキューを含めます。

## 品質ゲート
- `config/rules.yml` の閾値を下回るフィールドはレビューキューに送られます。
- クエリ検出またはマッピングの信頼度が低い場合、`review_required=true` をマークします。

## 参照
- `REFERENCE.md`
- `REPORT_TEMPLATE.md`
- `RUNBOOK.md`
