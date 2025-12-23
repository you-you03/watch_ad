# リファレンス - Google Ads Watch

## スコープ
- Google検索の広告（検索結果の上部/下部）
- ディスプレイ広告、動画広告、ショッピング広告は除外

## スクリーンショット入力
- シークレットモード、固定ロケールとデバイス
- 1つの検索結果につき1つのスクリーンショット
- ファイル名は任意（クエリは検索ボックスのテキストから検出）

## スナップショットスキーマ（ad_unit）
- keyword_id: "kw01"
- keyword_label: 文字列
- observed_query: 文字列 | null
- query_confidence: 0.0-1.0
- mapping_confidence: 0.0-1.0
- observed_at: ISO8601
- position: "top" | "bottom" | "unknown"
- advertiser: 文字列 | null
- headline: 文字列 | null
- description: 文字列 | null
- display_url: 文字列 | null
- landing_url_hint: 文字列 | null
- ocr_confidence: 0.0-1.0
- review_required: ブール値
- evidence_image: captures/<DATE>/<filename>.png

## レビューゲート
- query_confidence < 閾値
- mapping_confidence < 閾値
- OCR信頼度が低い、または疑わしい文字
- 重要なフィールドの欠落（headline、display_url）

## 差分
- new_ads, removed_ads, changed_ads, unchanged_ads
- headline + display_url を使用して keyword_id 内で比較

## レポートセクション
- エグゼクティブサマリー
- 変更点
- レビューキュー
- 証拠
