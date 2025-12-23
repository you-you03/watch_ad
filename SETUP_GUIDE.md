# Watch_Ad 設定ガイド

## 目次
1. [前提条件](#前提条件)
2. [初期設定](#初期設定)
3. [設定ファイル](#設定ファイル)
4. [Notion連携設定](#notion連携設定)
5. [GitHub Actions設定](#github-actions設定)
6. [使用方法](#使用方法)

## 前提条件

### 必要なソフトウェア
- Python 3.11以上
- Tesseract OCR（日本語対応）
- Node.js（GitHub Actions使用時のみ）

### Pythonパッケージのインストール
```bash
pip install -r requirements.txt
```

### Tesseract OCRのインストール

**macOS:**
```bash
brew install tesseract tesseract-lang
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr tesseract-ocr-jpn
```

**Windows:**
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) からインストーラーをダウンロード
- インストール後、環境変数PATHに追加

## 初期設定

### 1. ディレクトリ構造の確認
プロジェクトには以下のディレクトリが必要です：
```
Watch_Ad/
├── captures/          # スクリーンショット保存先
├── config/            # 設定ファイル
├── data/
│   ├── ocr/          # OCR結果
│   ├── reports/      # 生成レポート
│   └── snapshots/    # スナップショットデータ
└── scripts/          # 実行スクリプト
```

### 2. ディレクトリの作成
```bash
mkdir -p captures data/ocr data/reports data/snapshots
```

## 設定ファイル

### 1. `config/keywords.yml` - キーワード設定

監視するキーワードを定義します。

```yaml
keywords:
  - id: kw01
    label: "車 買取"
  - id: kw02
    label: "Keyword 2"
  # ... 最大8つまで
```

**設定方法:**
- `id`: キーワードの一意な識別子（kw01-kw08）
- `label`: 実際の検索キーワード

### 2. `config/rules.yml` - OCRとレビュー設定

OCRの動作と品質ゲートの閾値を設定します。

```yaml
ocr:
  lang: "jpn+eng"  # OCR言語設定

query_detection:
  max_top_ratio: 0.25      # 検索ボックス検出の最大位置比率
  line_y_tolerance: 12     # Y座標の許容誤差
  min_query_length: 4      # 最小クエリ長

review_gate:
  confidence_threshold: 0.80              # 全体的な信頼度閾値
  query_confidence_threshold: 0.70        # クエリ検出の信頼度閾値
  mapping_confidence_threshold: 0.70      # マッピングの信頼度閾値
  min_headline_length: 6                  # 最小ヘッドライン長
  suspicious_char_ratio: 0.20             # 疑わしい文字の比率
```

**設定の調整:**
- 信頼度が低すぎる場合: 閾値を下げる（例: 0.70 → 0.60）
- 誤検出が多い場合: 閾値を上げる（例: 0.70 → 0.80）

## Notion連携設定

### 1. Notion APIトークンの取得

1. [Notion Integrations](https://www.notion.so/my-integrations) にアクセス
2. 「新しいインテグレーション」を作成
3. 名前を設定（例: "Ads Watch"）
4. トークンをコピー（`secret_` で始まる文字列）

### 2. Notionデータベースの作成

`NOTION_SCHEMA.md` に記載されているスキーマに従ってデータベースを作成：

- **データベース名**: Ads Watch Reports
- **プロパティ**:
  - Name (タイトル): "Weekly Ads Watch - YYYY-MM-DD"
  - Date (日付)
  - Status (選択): Draft / Published / Missing Captures
  - Capture Count (数値)
  - Review Count (数値)
  - Keywords (複数選択): kw01-kw08
  - Run ID (テキスト)
  - Snapshot File (ファイル)

### 3. データベースへのアクセス権限付与

1. 作成したデータベースページを開く
2. 右上の「共有」をクリック
3. 作成したインテグレーションを追加

### 4. データベースIDの取得

1. データベースページのURLから取得
   - URL例: `https://www.notion.so/workspace/xxxxxxxxxxxxxxxxxxxxxxxx`
   - `xxxxxxxxxxxxxxxxxxxxxxxx` の部分がデータベースID
2. または、データベースページを開き、URLの最後の32文字

### 5. 環境変数の設定

**ローカル実行時:**
```bash
export NOTION_TOKEN="secret_xxxxxxxxxxxx"
export NOTION_DATABASE_ID="xxxxxxxxxxxxxxxxxxxxxxxx"
```

**永続化する場合（.zshrc または .bashrc に追加）:**
```bash
echo 'export NOTION_TOKEN="secret_xxxxxxxxxxxx"' >> ~/.zshrc
echo 'export NOTION_DATABASE_ID="xxxxxxxxxxxxxxxxxxxxxxxx"' >> ~/.zshrc
source ~/.zshrc
```

## GitHub Actions設定

### 1. シークレットの設定

GitHubリポジトリの Settings > Secrets and variables > Actions で以下を設定：

- `ANTHROPIC_API_KEY`: Claude APIキー（Claude Code CLI用）
- `NOTION_TOKEN`: Notion APIトークン
- `NOTION_DATABASE_ID`: NotionデータベースID

### 2. ワークフローの確認

`.github/workflows/ads_watch.yml` が正しく設定されているか確認：
- 毎週月曜日の0時に自動実行
- 手動実行も可能（workflow_dispatch）

## 使用方法

### 1. スクリーンショットの取得

`CAPTURE_GUIDE.md` に従ってスクリーンショットを取得：

1. Chromeでシークレットウィンドウを開く
2. ブックマークフォルダ（8つのキーワード）をタブで開く
3. 広告が表示されるようにスクロール
4. タブごとにスクリーンショットを撮影
5. `captures/YYYY-MM-DD/` に保存

### 2. パイプラインの実行

**ローカル実行:**
```bash
# 最新のキャプチャ日を使用
python scripts/run_pipeline.py

# 特定の日付を指定
python scripts/run_pipeline.py --date 2024-01-15

# Claude処理をスキップ
python scripts/run_pipeline.py --skip-claude

# Notionに公開
python scripts/run_pipeline.py --publish-notion
```

### 3. レポートの確認

生成されたレポートを確認：
```bash
cat data/reports/YYYY-MM-DD.md
```

### 4. Notionへの公開

```bash
# 環境変数が設定されていることを確認
echo $NOTION_TOKEN
echo $NOTION_DATABASE_ID

# 公開
python scripts/notion_publish.py --date 2024-01-15
```

## トラブルシューティング

### OCRが動作しない
- Tesseractが正しくインストールされているか確認
- `tesseract --version` でバージョン確認
- 日本語パッケージがインストールされているか確認

### クエリ検出が失敗する
- スクリーンショットの解像度を確認
- 検索ボックスが画面に含まれているか確認
- `config/rules.yml` の `query_detection` 設定を調整

### Notion連携が失敗する
- APIトークンが正しいか確認
- データベースIDが正しいか確認
- インテグレーションにデータベースへのアクセス権限があるか確認

### 信頼度が低すぎる
- `config/rules.yml` の `review_gate` の閾値を調整
- スクリーンショットの品質を向上させる

## 次のステップ

1. `config/keywords.yml` で監視キーワードを設定
2. 最初のスクリーンショットを取得
3. パイプラインを実行して動作確認
4. Notion連携を設定（オプション）
5. GitHub Actionsを設定して自動化（オプション）

