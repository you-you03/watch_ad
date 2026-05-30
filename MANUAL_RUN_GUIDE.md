# 手動実行ガイド

## 前提条件の確認

### 1. 環境変数の設定

Claude APIを使用するため、環境変数を設定してください：

```bash
# 現在のシェルセッションで設定（一時的）
export ANTHROPIC_API_KEY="sk-ant-..."

# 永続的に設定する場合（.zshrc または .bashrc に追加）
echo 'export ANTHROPIC_API_KEY="sk-ant-..."' >> ~/.zshrc
source ~/.zshrc
```

### 2. 必要なツールの確認

以下のコマンドで確認できます：

```bash
# Python
python3 --version

# Tesseract OCR
tesseract --version

# Claude CLI
claude --version

# Pythonパッケージ
pip list | grep -E "requests|pytesseract|Pillow|PyYAML"
```

## 実行手順

### ステップ1: スクリーンショットの準備

`CAPTURE_GUIDE.md` に従ってスクリーンショットを取得し、`captures/YYYY-MM-DD/` に保存してください。

例：
```bash
mkdir -p captures/2024-12-23
# スクリーンショットを captures/2024-12-23/ に保存
```

### ステップ2: パイプラインの実行

#### 方法A: 最新のキャプチャ日を自動検出

```bash
python3 scripts/run_pipeline.py
```

#### 方法B: 特定の日付を指定

```bash
python3 scripts/run_pipeline.py --date 2024-12-23
```

#### 方法C: Claude処理をスキップ（OCRのみ）

```bash
python3 scripts/run_pipeline.py --skip-claude
```

#### 方法D: Notionにも公開

```bash
# 環境変数も設定が必要
export NOTION_TOKEN="secret_..."
export NOTION_DATABASE_ID="..."

python3 scripts/run_pipeline.py --publish-notion
```

### ステップ3: 結果の確認

#### レポートの確認

```bash
cat data/reports/YYYY-MM-DD.md
```

#### スナップショットの確認

```bash
cat data/snapshots/YYYY-MM-DD.json
```

## 実行例

### 完全な実行例

```bash
# 1. 環境変数の設定（まだ設定していない場合）
export ANTHROPIC_API_KEY="sk-ant-..."

# 2. 今日の日付でキャプチャディレクトリを作成
DATE=$(date +%Y-%m-%d)
mkdir -p captures/$DATE

# 3. スクリーンショットを captures/$DATE/ に保存
# （手動でスクリーンショットを撮影）

# 4. パイプラインを実行
python3 scripts/run_pipeline.py --date $DATE

# 5. レポートを確認
cat data/reports/$DATE.md
```

## トラブルシューティング

### エラー: "No capture folders found under captures/"

- `captures/` ディレクトリに日付フォルダ（例: `2024-12-23/`）が存在するか確認
- スクリーンショットが正しい場所に保存されているか確認

### エラー: "ANTHROPIC_API_KEY is not set"

- 環境変数が設定されているか確認: `echo $ANTHROPIC_API_KEY`
- 設定方法は上記の「環境変数の設定」を参照

### エラー: "claude: command not found"

- Claude CLIがインストールされているか確認: `which claude`
- インストール: `npm install -g @anthropic-ai/claude-code`

### OCRが動作しない

- Tesseractがインストールされているか確認: `tesseract --version`
- 日本語パッケージがインストールされているか確認
- macOS: `brew install tesseract tesseract-lang`

### レポートが生成されない

- `data/ocr/YYYY-MM-DD/job.json` が生成されているか確認
- Claude APIのレスポンスを確認（エラーメッセージをチェック）

## 各ステップの詳細

### OCR処理

```bash
python3 scripts/ocr_tesseract.py \
  --input-dir captures/2024-12-23 \
  --output-dir data/ocr/2024-12-23 \
  --lang jpn+eng
```

### ジョブファイルの生成

```bash
python3 scripts/build_job.py \
  --ocr-dir data/ocr/2024-12-23 \
  --keywords config/keywords.yml \
  --rules config/rules.yml \
  --output data/ocr/2024-12-23/job.json
```

### Claude構造化処理

```bash
python3 scripts/claude_structuring.py --date 2024-12-23
```

### Notion公開（オプション）

```bash
python3 scripts/notion_publish.py --date 2024-12-23
```

