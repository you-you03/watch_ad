#!/usr/bin/env python3
"""レポートファイルを修正するスクリプト"""
import json
import re
from pathlib import Path

report_path = Path("data/reports/2025-12-23.md")
snapshot_path = Path("data/snapshots/2025-12-23.json")
latest_path = Path("data/snapshots/latest.json")

# レポートファイルを読み込み
content = report_path.read_text(encoding="utf-8")

# JSONコードブロックを抽出
json_match = re.search(r'```json\n(.*?)\n```', content, re.DOTALL)
if json_match:
    json_content = json_match.group(1)
else:
    # コードブロックがない場合、全体をJSONとして扱う
    json_content = content.replace("```json\n", "").replace("```\n", "").strip()

# JSONをパース
data = json.loads(json_content)
report_markdown = data.get("report_markdown", "")
snapshot = data.get("snapshot", {})

# レポートを正しい形式で保存
report_path.write_text(report_markdown, encoding="utf-8")
print(f"✅ レポートを修正しました: {report_path}")

# スナップショットも正しく保存
snapshot_path.write_text(
    json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8"
)
latest_path.write_text(
    json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(f"✅ スナップショットを修正しました: {snapshot_path}")

