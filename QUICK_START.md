# クイックスタート - 手動実行

## 🚀 すぐに始める

### 1. Claude APIキーの設定

APIキーを環境変数に設定します：

```bash
export ANTHROPIC_API_KEY="sk-ant-あなたのAPIキー"
```

**永続的に設定する場合：**
```bash
echo 'export ANTHROPIC_API_KEY="sk-ant-あなたのAPIキー"' >> ~/.zshrc
source ~/.zshrc
```

### 2. スクリーンショットの準備

`CAPTURE_GUIDE.md` に従って、スクリーンショットを取得してください。

```bash
# 今日の日付でディレクトリを作成
DATE=$(date +%Y-%m-%d)
mkdir -p captures/$DATE

# スクリーンショットを captures/$DATE/ に保存
# （例: screenshot1.png, screenshot2.png など）
```

### 3. パイプラインの実行

```bash
# 最新のキャプチャ日を自動検出して実行
python3 scripts/run_pipeline.py

# または、特定の日付を指定
python3 scripts/run_pipeline.py --date 2024-12-23
```

### 4. 結果の確認

```bash
# レポートを表示
cat data/reports/$(date +%Y-%m-%d).md

# または、特定の日付
cat data/reports/2024-12-23.md
```

## 📝 実行の流れ

1. **OCR処理** - スクリーンショットからテキストを抽出
2. **ジョブファイル生成** - OCR結果を構造化
3. **Claude処理** - 広告データを構造化し、レポートを生成
4. **レポート保存** - `data/reports/` にMarkdown形式で保存

## ⚙️ オプション

### Notionにも公開する場合

```bash
export NOTION_TOKEN="secret_..."
export NOTION_DATABASE_ID="..."

python3 scripts/run_pipeline.py --publish-notion
```

### Claude処理をスキップ（OCRのみ）

```bash
python3 scripts/run_pipeline.py --skip-claude
```

## 🔍 トラブルシューティング

詳細は `MANUAL_RUN_GUIDE.md` を参照してください。

