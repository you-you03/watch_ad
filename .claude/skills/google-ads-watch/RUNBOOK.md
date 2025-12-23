# 運用マニュアル - Google Ads Watch

## 週次フロー
1. `captures/YYYY-MM-DD/` にスクリーンショットを保存します（任意のファイル名）。
2. ローカルで `python scripts/run_pipeline.py --date YYYY-MM-DD` を実行するか、CIを実行させます。
3. `data/reports/<DATE>.md` とレビューキューを確認します。
4. Notionに公開します（オプション）。

## トラブルシューティング
- OCRが検索ボックスのテキストを見逃す場合、スクリーンショットのクロップと解像度を確認してください。
- マッピング信頼度が低い場合、`config/rules.yml` の閾値を調整してください。
