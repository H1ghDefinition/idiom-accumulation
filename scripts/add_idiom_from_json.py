from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from add_idiom import main as add_main


def main() -> None:
    parser = argparse.ArgumentParser(description="从 JSON 文件加入个人成语积累")
    parser.add_argument("--json-file", required=True, help="包含成语字段的 JSON 文件路径")
    parser.add_argument("--dictionary-db", help="词典 SQLite 路径")
    parser.add_argument("--progress-db", help="学习记录 SQLite 路径")
    parser.add_argument("--timezone", help="复习日期时区，默认 local")
    args = parser.parse_args()
    path = Path(args.json_file).expanduser()
    if not path.is_file():
        raise SystemExit(f"JSON 文件不存在: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit("JSON 文件根节点必须是对象")
    word = data.get("word", "").strip()
    if not word:
        raise SystemExit("JSON 中缺少必填字段: word")
    sys.argv = [
        "add_idiom.py",
        "--word", word,
        "--pinyin", data.get("pinyin", ""),
        "--abbreviation", data.get("abbreviation", ""),
        "--explanation", data.get("explanation", ""),
        "--derivation", data.get("derivation", ""),
        "--example", data.get("example", ""),
        "--comprehensive_summary", data.get("comprehensive_summary", ""),
        "--note", data.get("note", ""),
        "--tags", data.get("tags", ""),
        "--difficulty", data.get("difficulty", "medium"),
    ]
    if args.dictionary_db:
        sys.argv += ["--dictionary-db", args.dictionary_db]
    if args.progress_db:
        sys.argv += ["--progress-db", args.progress_db]
    if args.timezone:
        sys.argv += ["--timezone", args.timezone]
    add_main()


if __name__ == "__main__":
    main()
